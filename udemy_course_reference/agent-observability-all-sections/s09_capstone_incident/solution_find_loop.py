from collections import Counter
from labkit import make_runs
runs = make_runs(400, seed=21, inject={"slow_fetch": 0.06, "truncated": 0.05, "cost_rollup": 0.03, "loop": 0.02})
n = sum(sum(s["name"].startswith("tool.") for s in r["spans"]) >= 6 for r in runs)
print("runs with >= 6 tool calls:", n, "| seeded loop:", dict(Counter(f for r in runs for f in r["faults"]))["loop"])
