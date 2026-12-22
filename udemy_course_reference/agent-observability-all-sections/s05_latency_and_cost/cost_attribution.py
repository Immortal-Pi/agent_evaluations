"""5.4: attribute cost to a feature, a user, a customer. Needs run.feature / run.user / run.tenant on the root span."""
from collections import defaultdict
from labkit import make_runs

runs = make_runs(400, seed=7)
for key in ("feature", "tenant", "user"):
    agg = defaultdict(lambda: [0, 0.0])
    for r in runs:
        a = agg[r[key]]; a[0] += 1; a[1] += r["spans"][0]["attrs"]["run.cost_usd"]
    top = sorted(agg.items(), key=lambda kv: -kv[1][1])[:3]
    print(f"by {key}: " + "  ".join(f"{k}: {n} runs ${c:.5f}" for k, (n, c) in top))
tot = sum(r["spans"][0]["attrs"]["run.cost_usd"] for r in runs)
print(f"total for {len(runs)} runs: ${tot:.5f}  (illustrative prices, see labkit.py)")
