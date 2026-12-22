from collections import defaultdict
from labkit import make_runs

BUDGET = {"summarise": 0.004}
DEFAULT = 0.006
spend = defaultdict(float)
first = None
for n, r in enumerate(make_runs(300, seed=7), 1):
    f = r["feature"]
    spend[f] += r["spans"][0]["attrs"]["run.cost_usd"]
    if first is None and spend[f] > BUDGET.get(f, DEFAULT):
        first = (f, n, spend[f])
print("first feature over budget (feature, run number, USD):", first)
print({k: round(v, 5) for k, v in spend.items()})
