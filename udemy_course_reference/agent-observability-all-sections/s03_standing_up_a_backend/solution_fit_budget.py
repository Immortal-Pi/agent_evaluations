import json, statistics
from labkit import make_runs

runs = make_runs(200, seed=7)
spr = statistics.mean(len(r["spans"]) for r in runs)
bps = statistics.mean(len(json.dumps(s)) for r in runs for s in r["spans"])
cost = lambda f: 5_000_000 * f * spr * 30 * bps / 1e9 * 0.023
best = max(f / 100 for f in range(1, 101) if cost(f / 100) < 5)
print(f"largest fraction under $5/month: {best:.2f}  (cost {cost(best):.2f}; at {best + 0.01:.2f}: {cost(best + 0.01):.2f})")
