"""8.1: read an unfamiliar trace in the order that works under pressure: ask/answer, time by span type, shape, THEN errors.
    python read_trace.py [index]   (index into the seeded runs; default shows a failed one)"""
import sys
from collections import defaultdict
from labkit import make_runs

runs = make_runs(100, seed=7, inject={"malformed": 0.1})
r = runs[int(sys.argv[1])] if len(sys.argv) > 1 else next(x for x in runs if "malformed" in x["faults"])
root = r["spans"][0]
print("1. asked   :", r["query"]); print("   answered:", r["answer"])
print(f"2. total {root['dur_ms']:.0f} ms (the ROOT span's duration, not max(end)-min(start) of a flat list)")
t = defaultdict(float)
for s in r["spans"][1:]:
    if s["parent_id"] == root["span_id"]: t[s["name"].split(".")[0]] += s["dur_ms"]
print("   by direct child type:", {k: round(v) for k, v in t.items()})
print("3. shape   : llm calls", sum(s["name"].startswith("llm.step") for s in r["spans"]), "| tool calls", sum(s["name"].startswith("tool.") for s in r["spans"]))
print("4. errors LAST:")
for i, s in enumerate(r["spans"]):
    if s["status"] == "ERROR":
        after = [x["name"] for x in r["spans"][i + 1:]]
        print(f"   {s['name']} {s['attrs'].get('tool.error')}; what ran AFTER it: {after}")
