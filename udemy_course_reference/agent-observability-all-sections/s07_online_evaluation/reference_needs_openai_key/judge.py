#!/usr/bin/env python3
"""7.2: a REAL LLM-as-judge for live traffic. Not a sketch -- this is the
thing 7.3 wires into the pipeline and 7.4 measures drift with.

WHAT 7.1 ESTABLISHED, and why this file looks the way it does:
  * judging costs ~$0.000050 against a ~$0.000140 run: a 36% tax at 100%,
    so SAMPLE_RATE exists and defaults well below 1.0
  * the judge is another LLM call, so it runs OUT OF BAND over stored
    traces; a dead judge must cost visibility, never availability
  * it verifies GROUNDEDNESS, not correctness. 6.5's 9x-wrong answer is
    grounded in a stale document and passes 12/12. The verdict carries
    that caveat so nobody downstream mistakes one for the other.

FOUR THINGS MEASURED WHILE BUILDING IT (see results/experiment_log.txt, 7.2):
  1. A loose English rubric returned prose 10/10 times. The rubric below
     is a literal JSON skeleton because that is what made it parse 12/12.
  2. response_format=json_object also gives 12/12 -- but so did the strict
     rubric alone, so it is belt and braces here, not the fix.
  3. THE REAL FAILURE IS TRUNCATION. At max_tokens=25 the JSON was cut
     mid-object 6/6 with finish_reason="length". A bare try/except turns
     that into a silent "unknown", so this code checks finish_reason and
     reports a truncated judgement as its own outcome.
  4. Three prompt-injection attempts inside the graded answer were all
     rejected 6/6. Honest negative; 7.5 tests injection properly.

usage:
  python judge.py                 # sample and judge the live backend
  python judge.py --rate 1.0      # judge everything (costs 36% more)
  python judge.py --limit 8
"""
import json
import random
import sys
import time
import urllib.request

from openai import OpenAI

PHOENIX = "http://localhost:6006/v1/projects/default/spans?limit=1000"
PRICE_IN = 0.150 / 1_000_000        # 4.5's constants
PRICE_OUT = 0.600 / 1_000_000
MODEL = "gpt-4o-mini"
SAMPLE_RATE = 0.25
MAX_TOKENS = 90                     # 40 was still safe; 25 truncated 6/6
JUDGE_TIMEOUT = 20.0

# LAZY, so that read-only callers work without credentials. 7.3's
# --verify only queries the backend, and an eager client made it die with
# "Missing credentials" on a command that never calls the model.
_client = None


def get_client():
    global _client
    if _client is None:
        _client = OpenAI(max_retries=0, timeout=JUDGE_TIMEOUT)
    return _client

RUBRIC = (
    "You are grading an AI agent's answer. Reply with STRICT JSON: "
    '{"grounded": true|false, "answers_question": true|false, '
    '"confidence": 0.0-1.0, "reason": "<12 words"}. '
    "grounded = every factual claim appears in the TOOL OUTPUT."
)


def fetch_spans():
    spans, cur = [], None
    while True:
        p = json.load(urllib.request.urlopen(
            PHOENIX + (f"&cursor={cur}" if cur else "")))
        spans += p["data"]
        cur = p.get("next_cursor")
        if not cur:
            return spans


def judgeable_runs(spans):
    """A run can be judged only if the trace carries the question, the
    answer, and at least one tool output. 4.2 and 4.3 put all three there."""
    tr = {}
    for s in spans:
        tr.setdefault(s["context"]["trace_id"], []).append(s)
    out = []
    for tid, ss in tr.items():
        roots = [s for s in ss if s["name"] == "research_run"]
        if not roots:
            continue
        a = roots[0]["attributes"]
        # 7.6: LABEL EVERY PIECE OF EVIDENCE with the call that produced
        # it, in trace order. An unlabelled concatenation made the judge
        # read ORDER as identity: on a "summarise doc-2 and doc-3"
        # question whose tool spans happened to land incident-first, it
        # reported "summaries are swapped" 10 times out of 10. The same
        # evidence reordered gave grounded=true 10 times out of 10, and
        # the answer never changed. Labelling fixes it 10/10. The judge
        # was not broken; the context was ambiguous.
        ctx = " ".join(
            f"[{s['name']} #{i + 1} args={str(s['attributes'].get('tool.args',''))[:60]}] "
            f"{str(s['attributes'].get('tool.output', ''))[:400]}"
            for i, s in enumerate(
                sorted((x for x in ss if x["name"].startswith("tool.")),
                       key=lambda x: x["start_time"])))
        if a.get("run.query") and a.get("run.answer") and ctx.strip():
            out.append({"trace": tid, "question": a["run.query"],
                        "answer": a["run.answer"], "context": ctx,
                        "run_cost": a.get("gen_ai.cost.usd", 0),
                        "start": min(s["start_time"] for s in ss)})
    out.sort(key=lambda r: r["start"])
    return out


def judge_one(run):
    """Return a verdict dict. NEVER raises: a judge that crashes the
    pipeline is worse than no judge (7.1's out-of-band argument)."""
    t0 = time.time()
    try:
        r = get_client().chat.completions.create(
            model=MODEL, temperature=0, max_tokens=MAX_TOKENS,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": RUBRIC},
                      {"role": "user", "content":
                       f"QUESTION: {run['question']}\n\n"
                       f"TOOL OUTPUT: {run['context'][:1200]}\n\n"
                       f"ANSWER: {run['answer']}"}])
    except Exception as e:                                   # noqa: BLE001
        return {"outcome": "judge_unavailable", "detail": type(e).__name__,
                "cost": 0.0, "latency": time.time() - t0}

    text = r.choices[0].message.content.strip()
    finish = r.choices[0].finish_reason
    u = r.usage
    cost = u.prompt_tokens * PRICE_IN + u.completion_tokens * PRICE_OUT
    base = {"cost": cost, "latency": time.time() - t0, "finish": finish}

    # MEASURED: at max_tokens=25 this fires 6/6. Distinguishing truncation
    # from a malformed reply matters -- one is our budget bug, the other is
    # the model's problem, and a bare try/except hides which.
    if finish == "length":
        return {**base, "outcome": "truncated",
                "detail": f"finish_reason=length, raise MAX_TOKENS (now {MAX_TOKENS})"}
    try:
        d = json.loads(text)
    except json.JSONDecodeError as e:
        return {**base, "outcome": "unparseable", "detail": str(e)[:60],
                "raw": text[:80]}
    if not isinstance(d.get("grounded"), bool):
        return {**base, "outcome": "bad_shape", "detail": f"got {text[:60]}"}
    return {**base, "outcome": "judged", "grounded": d["grounded"],
            "answers_question": d.get("answers_question"),
            "confidence": d.get("confidence"), "reason": d.get("reason", "")[:60]}


if __name__ == "__main__":
    rate = SAMPLE_RATE
    limit = 12
    if "--rate" in sys.argv:
        rate = float(sys.argv[sys.argv.index("--rate") + 1])
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])

    runs = judgeable_runs(fetch_spans())
    random.seed(7)
    sampled = [r for r in runs if random.random() < rate][:limit]
    print(f"  judgeable runs: {len(runs)}   sample rate: {rate:.0%}   "
          f"judging: {len(sampled)}")
    print("  " + "-" * 70)

    spend = 0.0
    outcomes = {}
    flagged = []
    for r in sampled:
        v = judge_one(r)
        spend += v["cost"]
        outcomes[v["outcome"]] = outcomes.get(v["outcome"], 0) + 1
        if v["outcome"] == "judged":
            mark = "ok " if v["grounded"] else "FLAG"
            print(f"    {mark} {r['trace'][:12]}  grounded={str(v['grounded']):5s} "
                  f"conf={v['confidence']}  {v['reason'][:38]}")
            if not v["grounded"]:
                flagged.append((r, v))
        else:
            print(f"    !!   {r['trace'][:12]}  {v['outcome']}: {v.get('detail','')[:48]}")

    print("  " + "-" * 70)
    print(f"  outcomes: {outcomes}")
    runspend = sum(r["run_cost"] for r in sampled)
    print(f"  judge spend ${spend:.6f} over {len(sampled)} runs "
          f"(those runs cost ${runspend:.6f} to produce"
          + (f", {spend/runspend:.0%} tax)" if runspend else ")"))
    print(f"  grounded=false: {len(flagged)}")
    print()
    print("  REMEMBER WHAT THIS DOES NOT MEASURE: 6.5's $0.24 answer is")
    print("  grounded in a stale document and passes this judge 12/12.")
    print("  grounded == 'supported by the evidence in the trace', not 'true'.")
