#!/usr/bin/env python3
"""7.3: put the judge's verdict back ON THE TRACE, not in a side table.

7.2's judge.py prints to a terminal, which is fine for a demo and useless
in production: nothing else can query it. This attaches each verdict to the
run it graded, as a child span of research_run, so every tool you already
have -- 6.7's alert, a Phoenix filter, a Grafana panel -- can see it with
no new plumbing.

THE MECHANISM, verified against live Phoenix before this file was written:
    build a SpanContext from the STORED trace_id and the root's span_id
    wrap it in NonRecordingSpan and set_span_in_context
    open "judge.verdict" inside that context
The verdict lands inside the original trace hours after the run finished.
Measured: trace 5eb8fab95112088b went from 6 spans to 7, the new one
nesting under research_run.

TWO THINGS THAT SILENTLY DROP THE SPAN, both found the hard way:
  * is_remote must be True. The context did not come from this process.
  * TraceFlags(0x01) -- the sampled bit. Without it the span is created,
    exported, and discarded, and nothing anywhere tells you.

WHY A SPAN AND NOT AN ATTRIBUTE ON THE ROOT: you cannot mutate a span that
has already been exported. The run is finished and immutable. A child span
is the only honest way to add information after the fact, and it carries
its own timestamp, which is what 7.4 needs to plot drift.

usage:
  python judge_writeback.py --rate 0.25       # sample, judge, write back
  python judge_writeback.py --limit 6
  python judge_writeback.py --verify          # count verdicts in the backend
"""
import sys
import time

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import (NonRecordingSpan, SpanContext, TraceFlags,
                                 set_span_in_context)

import judge as J          # 7.2's judge, imported rather than reimplemented

PHOENIX_OTLP = "http://localhost:6006/v1/traces"

_provider = TracerProvider(resource=Resource.create(
    {"service.name": "obs-bench.judge"}))
_provider.add_span_processor(BatchSpanProcessor(
    OTLPSpanExporter(endpoint=PHOENIX_OTLP)))
_tracer = _provider.get_tracer("obs-bench.judge")


def parent_context(trace_id_hex, span_id_hex):
    """Reconstruct the run's context so the verdict nests under it.

    is_remote=True and the sampled flag are both load-bearing -- drop
    either and the span vanishes without an error anywhere.
    """
    return set_span_in_context(NonRecordingSpan(SpanContext(
        trace_id=int(trace_id_hex, 16),
        span_id=int(span_id_hex, 16),
        is_remote=True,
        trace_flags=TraceFlags(0x01))))


def write_verdict(run, verdict):
    ctx = parent_context(run["trace"], run["root_span"])
    with _tracer.start_as_current_span("judge.verdict", context=ctx) as s:
        s.set_attribute("judge.outcome", verdict["outcome"])
        s.set_attribute("judge.model", J.MODEL)
        s.set_attribute("judge.cost.usd", round(verdict.get("cost", 0.0), 8))
        s.set_attribute("judge.latency_ms",
                        round(verdict.get("latency", 0.0) * 1000, 1))
        if verdict["outcome"] == "judged":
            s.set_attribute("judge.grounded", verdict["grounded"])
            s.set_attribute("judge.confidence", float(verdict["confidence"]))
            s.set_attribute("judge.reason", verdict["reason"])
            # a FAILED grading is not a failed run: the run may be fine and
            # the judge wrong. 7.6 is entirely about that. Status stays unset.
        else:
            s.set_attribute("judge.detail", verdict.get("detail", "")[:120])


def runs_with_roots(spans):
    """judge.judgeable_runs() plus the root span id, which write-back needs
    and 7.2's terminal version had no reason to keep."""
    by_trace = {}
    for s in spans:
        by_trace.setdefault(s["context"]["trace_id"], []).append(s)
    out = []
    for r in J.judgeable_runs(spans):
        ss = by_trace[r["trace"]]
        root = [s for s in ss if s["name"] == "research_run"][0]
        # never grade a verdict, or the judge feeds on its own output
        if any(s["name"] == "judge.verdict" for s in ss):
            continue
        out.append({**r, "root_span": root["context"]["span_id"]})
    return out


if __name__ == "__main__":
    import random
    spans = J.fetch_spans()
    if "--verify" in sys.argv:
        v = [s for s in spans if s["name"] == "judge.verdict"]
        g = sum(1 for s in v if s["attributes"].get("judge.grounded") is True)
        b = sum(1 for s in v if s["attributes"].get("judge.grounded") is False)
        print(f"  judge.verdict spans in the backend: {len(v)}")
        print(f"    grounded=true  {g}")
        print(f"    grounded=false {b}")
        traces = {s["context"]["trace_id"] for s in v}
        print(f"    attached to {len(traces)} distinct traces")
        sys.exit(0)

    rate = float(sys.argv[sys.argv.index("--rate") + 1]) if "--rate" in sys.argv else 0.25
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 8

    pool = runs_with_roots(spans)
    random.seed(11)
    sampled = [r for r in pool if random.random() < rate][:limit]
    print(f"  ungraded judgeable runs: {len(pool)}   rate {rate:.0%}   "
          f"writing back: {len(sampled)}")
    print("  " + "-" * 66)
    for r in sampled:
        v = J.judge_one(r)
        write_verdict(r, v)
        if v["outcome"] == "judged":
            print(f"    {r['trace'][:12]}  grounded={str(v['grounded']):5s} "
                  f"conf={v['confidence']}  -> judge.verdict span written")
        else:
            print(f"    {r['trace'][:12]}  {v['outcome']}  -> recorded anyway")
    _provider.force_flush()
    time.sleep(2)
    print("  " + "-" * 66)
    print("  verdicts are now CHILD SPANS of the runs they grade.")
    print("  every existing query can see them: no new store, no join key.")
