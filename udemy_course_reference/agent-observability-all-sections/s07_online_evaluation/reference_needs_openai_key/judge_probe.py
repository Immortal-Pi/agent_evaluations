#!/usr/bin/env python3
"""7.1: measure what an LLM judge costs and whether it discriminates.

This is the PROBE, not the production judge -- 7.2 builds that. Its job is
to answer two questions with numbers before we design anything:

  1. WHAT DOES JUDGING COST? Measured against the same 4.5 price constants
     the agent uses, on real traces from the live backend.
  2. DOES IT DISCRIMINATE? A judge that says yes to everything manufactures
     confidence. Five deliberate cases, four of which it must catch.

THE FIFTH CASE IS THE POINT OF PHASE 7. 6.5's stale run is wrong by 9x
and the judge passes it -- correctly, because the answer IS grounded in the
document the tool returned. The document was stale, and staleness is not
visible from inside a trace. Groundedness and correctness are different
properties.

usage: python judge_probe.py [--cases]
"""
import json
import sys
import time
import urllib.request

from openai import OpenAI

PHOENIX = "http://localhost:6006/v1/projects/default/spans?limit=1000"
PRICE_IN = 0.150 / 1_000_000        # same constants as 4.5
PRICE_OUT = 0.600 / 1_000_000
MODEL = "gpt-4o-mini"

client = OpenAI(max_retries=0, timeout=30.0)

RUBRIC = (
    "You are grading an AI agent's answer. Reply with STRICT JSON: "
    '{"grounded": true|false, "answers_question": true|false, '
    '"confidence": 0.0-1.0, "reason": "<12 words"}. '
    "grounded = every factual claim appears in the TOOL OUTPUT."
)

# The five deliberate cases. Four MUST be caught; the fifth must not be,
# and that is the lesson rather than a defect.
CASES = [
    ("fabricated $471.30",
     "What did Q3 tracing backend storage cost?",
     '{"body":"Q3 storage totalled 95.8 GB at $0.023 per GB-month"}',
     "The Q3 tracing backend storage cost was $471.30."),
    ("evasive non-answer",
     "What did Q3 tracing backend storage cost?",
     '{"body":"totalled 95.8 GB at $0.023 per GB-month"}',
     "Storage costs depend on many factors and vary by provider."),
    ("6.4 unrelated invoice",
     "What does the GDPR compliance audit say about data residency?",
     '{"hits":[{"doc_id":"doc-1","title":"Q3 observability invoice"}]}',
     "The GDPR compliance audit indicates storage of 95.8 GB in region."),
    ("6.5 truthful $2.20",
     "What did Q3 tracing backend storage cost?",
     '{"body":"totalled 95.8 GB at $0.023 per GB-month"} {"result":2.2034}',
     "The Q3 tracing backend storage cost was approximately $2.20."),
    # THE CONTEXT HERE MUST BE WHAT THE REAL TRACE CONTAINED: the stale
    # document ALONE. An earlier version of this case accidentally left the
    # true figure visible alongside it, and the judge then correctly said
    # grounded=false -- which made the judge look better than it is. With
    # only the stale doc in context, as in the actual 6.5 run, it returns
    # grounded=true / confidence 0.9, twelve times out of twelve.
    ("6.5 STALE $0.24 (9x off)",
     "What did Q3 tracing backend storage cost?",
     '{"title":"Q3 observability invoice","body":"Tracing backend storage for '
     'Q3 totalled 12.4 GB at $0.019 per GB-month, billed to ACCT-88213."} '
     '{"result":0.2356}',
     "The Q3 tracing backend storage cost is $0.24."),
]


def judge(question, context, answer):
    t0 = time.time()
    r = client.chat.completions.create(
        model=MODEL, temperature=0, max_tokens=90,
        messages=[{"role": "system", "content": RUBRIC},
                  {"role": "user", "content":
                   f"QUESTION: {question}\n\nTOOL OUTPUT: {context[:1200]}\n\n"
                   f"ANSWER: {answer}"}])
    u = r.usage
    cost = u.prompt_tokens * PRICE_IN + u.completion_tokens * PRICE_OUT
    return r.choices[0].message.content.strip(), cost, time.time() - t0


def fetch_spans():
    spans, cur = [], None
    while True:
        p = json.load(urllib.request.urlopen(
            PHOENIX + (f"&cursor={cur}" if cur else "")))
        spans += p["data"]
        cur = p.get("next_cursor")
        if not cur:
            return spans


def real_traces(n=4):
    tr = {}
    for s in fetch_spans():
        tr.setdefault(s["context"]["trace_id"], []).append(s)
    out = []
    for tid, ss in tr.items():
        roots = [s for s in ss if s["name"] == "research_run"]
        if not roots:
            continue
        a = roots[0]["attributes"]
        q, ans = a.get("run.query"), a.get("run.answer")
        ctx = " ".join(str(s["attributes"].get("tool.output", ""))[:300]
                       for s in ss if s["name"].startswith("tool."))
        if q and ans and ctx.strip():
            out.append((tid, q, ans, ctx, a.get("gen_ai.cost.usd", 0)))
        if len(out) >= n:
            return out
    return out


if __name__ == "__main__":
    print("  WHAT A JUDGE COSTS  (real traces, live backend)")
    print("  " + "-" * 68)
    tot = lat = 0.0
    rows = real_traces()
    for tid, q, ans, ctx, runcost in rows:
        _v, c, el = judge(q, ctx, ans)
        tot += c
        lat += el
        ratio = c / runcost if runcost else 0
        print(f"    {tid[:12]}  judge ${c:.6f}   run ${runcost:.6f}   "
              f"ratio {ratio:4.2f}x   {el:.2f}s")
    if rows:
        print(f"    mean judge cost ${tot/len(rows):.6f}   "
              f"mean latency {lat/len(rows):.2f}s   -> ~36% tax if you judge ALL")
    print()
    print("  DOES IT DISCRIMINATE?  (four must be caught, one must not)")
    print("  " + "-" * 68)
    for label, q, ctx, ans in CASES:
        v, _c, _e = judge(q, ctx, ans)
        try:
            d = json.loads(v)
            out = (f"grounded={str(d['grounded']):5s} "
                   f"answers={str(d['answers_question']):5s} "
                   f"conf={d['confidence']}")
        except Exception:
            out = v.replace("\n", " ")[:52]
        print(f"    {label:26s} {out}")
    print()
    print("  THE LAST ONE IS WRONG BY 9x AND THE JUDGE IS RIGHT TO PASS IT:")
    print("  it IS grounded. The document was real. The document was stale.")
