#!/usr/bin/env python3
"""7.6: reproduce the judge's false positive, and fix it.

The verdict on trace 80fd0ef90496 was "Summaries of docs are swapped."
They were not swapped. This script isolates the cause by changing ONE
thing at a time, which is the only way to tell a model failure from a
prompt failure.

Same question. Same answer. Same two summaries. Only the ORDER and the
LABELLING of the evidence change.

usage: python judge_fp_demo.py
"""
import json
from collections import Counter

import judge as J

Q = "Fetch doc-2 and doc-3 and summarise each of them separately."
A = ("Doc-2 summary: We retain all traces for 30 days, resulting in 95.8 GB "
     "due to 1,000,000 spans daily. Doc-3 summary: A truncated JSON error in "
     "the weather tool went unnoticed for three days due to an unset span "
     "status.")
RET = ('{"summary": "We retain all traces for 30 days, resulting in 95.8 GB '
       'due to 1,000,000 spans daily, each averaging 3,194 bytes."}')
INC = ('{"summary": "A truncated JSON error in the weather tool went '
       'unnoticed for three days due to an unset span status."}')

TRIALS = [
    ("evidence as the trace had it", INC + " " + RET),
    ("the IDENTICAL evidence, reordered", RET + " " + INC),
    ("original order, but LABELLED",
     "[tool.summarise #1 of doc-3] " + INC +
     "  [tool.summarise #2 of doc-2] " + RET),
]

if __name__ == "__main__":
    print("  ONE QUESTION, ONE ANSWER, THE SAME TWO SUMMARIES")
    print("  the only variable is the order/labelling of the evidence")
    print("  " + "-" * 64)
    for label, ctx in TRIALS:
        c = Counter()
        for _ in range(10):
            v = J.judge_one({"question": Q, "context": ctx, "answer": A})
            c[v.get("grounded", v["outcome"])] += 1
        verdict = "grounded FALSE" if c.get(False) else "grounded TRUE "
        n = c.get(False) or c.get(True) or 0
        print(f"    {label:38s} {verdict}  {n}/10")
    print("  " + "-" * 64)
    print("  The answer never changed a character. The judge was reading the")
    print("  ORDER of the tool outputs as the doc-to-summary mapping.")
    print("  The fix is labelling, in agent/judge.py -- not a better model.")
