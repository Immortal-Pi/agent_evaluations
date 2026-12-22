"""labkit: a small, deterministic, OFFLINE stand-in for the course's research agent.

It uses the REAL OpenTelemetry SDK (TracerProvider, spans, attributes, status) and the
SAME span names and attribute names the course agent emits (research_run, llm.step.N,
tool.search, tool.fetch, subagent.summarise, gen_ai.usage.*, gen_ai.cost.usd, run.user ...).
What is simulated: there is no LLM and no network. Span durations are written onto the
spans from a seeded random generator, so every run on every machine gives the same numbers.
Prices are illustrative (0.15 / 0.60 USD per million tokens in / out).

    from labkit import make_runs
    runs = make_runs(200, seed=7, inject={"slow_fetch": 0.06})
    runs[0]["spans"][0]  # dict: name, trace_id, span_id, parent_id, start_s, dur_ms, status, attrs
"""
import json, random
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import Status, StatusCode

PRICE_IN, PRICE_OUT = 0.15 / 1e6, 0.60 / 1e6
TOOLS = {"search", "fetch", "calc"}
FEATURES = ["lookup", "summarise", "compare"]
TENANTS = ["acme", "globex"]


def _cost(tin, tout):
    return round(tin * PRICE_IN + tout * PRICE_OUT, 8)


def make_runs(n=200, seed=7, inject=None, users=20):
    """Return n runs. inject = {"slow_fetch": p, "truncated": p, "cost_rollup": p,
    "malformed": p, "loop": p, "halluc": p}: probability that a run carries that seeded fault."""
    inject = inject or {}
    rnd = random.Random(seed)
    exp = InMemorySpanExporter()
    prov = TracerProvider()
    prov.add_span_processor(SimpleSpanProcessor(exp))
    tr = prov.get_tracer("labkit")
    runs = []
    for i in range(n):
        faults = {k for k, p in inject.items() if rnd.random() < p}
        t = 1_000.0 + i * 30.0
        user = f"u-{rnd.randrange(users):03d}"
        feat = rnd.choice(FEATURES)
        ten = rnd.choice(TENANTS)
        run_id = f"{1789000000 + i}_{'fail' if faults & {'malformed','loop','halluc'} else 'ok'}"
        costs = {"main": 0.0, "sub": 0.0}
        state = {"t": t}

        def span(name, dur, attrs=None, kids=None, err=None):
            start = state["t"]
            s = tr.start_span(name, start_time=int(start * 1e9))
            with trace.use_span(s, end_on_exit=False):
                for k, v in (attrs or {}).items():
                    s.set_attribute(k, v)
                if kids:
                    kids()
                    end = state["t"]
                else:
                    end = start + dur
            if err:
                s.set_status(Status(StatusCode.ERROR, err))
            s.end(end_time=int(end * 1e9))
            state["t"] = end

        def llm(label, step, finish, bucket="main", extra=None):
            tin, tout = rnd.randrange(180, 320), rnd.randrange(15, 60)
            c = _cost(tin, tout)
            costs[bucket] += c
            label = f"step.{step}" if label == "step" else label
            a = {"gen_ai.system": "openai", "gen_ai.request.model": "sim-mini",
                 "gen_ai.usage.input_tokens": tin, "gen_ai.usage.output_tokens": tout,
                 "gen_ai.usage.total_tokens": tin + tout, "gen_ai.cost.usd": c,
                 "llm.step": label, "gen_ai.completion.finish_reason": finish}
            if step is not None:
                a["loop.iteration"] = step
            a.update(extra or {})
            span(f"llm.{label}" if step is None else f"llm.step.{step}", rnd.uniform(0.7, 1.4), a)

        def tool(name, args, out, dur, ok=True, step=0, err=None, extra=None):
            a = {"tool.name": name, "tool.args": json.dumps(args), "loop.iteration": step,
                 "tool.ok": ok, "tool.output": out}
            a.update(extra or {})
            span(f"tool.{name}", dur, a, err=err)

        body = f"Document about {feat} for account ACCT-{rnd.randrange(10000,99999)}."
        good = json.dumps({"title": "Incident note", "body": body})

        def run_body():
            q = f"Find the {feat} note for ACCT-{rnd.randrange(10000,99999)} (contact jo{i}@example.com)"
            state["root_q"] = q
            if "loop" in faults:
                for step in range(6):
                    llm("step", step, "tool_calls")
                    tool("search", {"q": "invoice"}, '{"hits": []}', 0.0002, step=step,
                         extra={"tool.result_count": 0, "tool.fallback_used": True})
                llm("step", 6, "length")
                return "I could not find it."
            llm("step", 0, "tool_calls")
            if "halluc" in faults:
                tool("lookup_invoice_db", {"id": "4412"}, "", 0.0001, ok=False, err="unknown tool",
                     extra={"tool.error": "unknown tool lookup_invoice_db"})
            else:
                tool("search", {"q": feat}, '{"hits": ["d1","d2"]}', 0.0002,
                     extra={"tool.result_count": 2})
            llm("step", 1, "tool_calls")
            slow = "slow_fetch" in faults
            if "malformed" in faults:
                tool("fetch", {"doc": "d1"}, good[:25], 0.01, ok=False, step=1, err="JSONDecodeError",
                     extra={"tool.error": "truncated JSON"})
                ans = "22.2 C"  # the agent answers anyway: the silent failure
                llm("step", 2, "stop")
                return ans
            trunc = "truncated" in faults
            tool("fetch", {"doc": "d1"}, good[:60] if trunc else good, 0.4 if slow else 0.0001, step=1,
                 extra={"tool.truncated": trunc, "tool.body_chars": len(body) // (2 if trunc else 1)})
            rounds = 2 if trunc else 1
            for _ in range(rounds):
                def kids():
                    llm("summarise", None, "stop", bucket="sub")
                span("subagent.summarise", 0, {"subagent.input_chars": len(body)}, kids)
            llm("step", 2, "stop")
            return body

        def root():
            state["ans"] = run_body()

        span("research_run", 0, {"run.id": run_id, "run.user": user, "run.feature": feat,
                                 "run.tenant": ten, "run.query": "(set below)"}, root)
        runs.append({"run_id": run_id, "user": user, "feature": feat, "tenant": ten,
                     "faults": sorted(faults), "answer": state["ans"], "query": state["root_q"],
                     "cost_main": round(costs["main"], 8), "cost_sub": round(costs["sub"], 8),
                     "_i": i})
    # group exported spans by trace
    by_trace = {}
    for s in exp.get_finished_spans():
        by_trace.setdefault(s.context.trace_id, []).append(s)
    ordered = sorted(by_trace.values(), key=lambda ss: min(x.start_time for x in ss))
    for r, ss in zip(runs, ordered):
        ss.sort(key=lambda x: (x.start_time, x.parent is not None))
        r["spans"] = [{
            "name": x.name, "trace_id": f"{x.context.trace_id:032x}", "span_id": f"{x.context.span_id:016x}",
            "parent_id": f"{x.parent.span_id:016x}" if x.parent else None,
            "start_s": x.start_time / 1e9, "dur_ms": round((x.end_time - x.start_time) / 1e6, 3),
            "status": x.status.status_code.name, "attrs": dict(x.attributes)} for x in ss]
        root_span = r["spans"][0]
        reported = r["cost_main"] + (0.0 if "cost_rollup" in r["faults"] else r["cost_sub"])
        root_span["attrs"]["run.cost_usd"] = round(reported, 8)
        root_span["attrs"]["run.answer"] = r["answer"]
        root_span["attrs"]["run.query"] = r["query"]
        r["run_cost_reported"] = root_span["attrs"]["run.cost_usd"]
    return runs
