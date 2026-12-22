"""6.7: ONE alert for "something broke and nobody saw it": run every detector over every run and report per type."""
from collections import Counter
from labkit import make_runs
import detectors

runs = make_runs(500, seed=7, inject={"malformed": 0.03, "loop": 0.02, "halluc": 0.02, "truncated": 0.04})
hits, by = [], Counter()
for r in runs:
    why = [(n, d(r)) for n, d in detectors.ALL.items() if d(r)]
    if why:
        hits.append(r); by.update(n for n, _ in why)
print(f"{len(runs)} runs, none raised an exception. {len(hits)} had a silent failure signal:")
for n, c in sorted(by.items()):
    print(f"  {n:<11}{c:>4}")
print("seeded:", dict(Counter(f for r in runs for f in r["faults"])))
