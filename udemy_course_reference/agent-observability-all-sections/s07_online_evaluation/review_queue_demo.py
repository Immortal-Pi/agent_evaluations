"""7.7: rank a human review queue by ISOLATION, not severity: a run only ONE independent signal flags goes first.
It is either a real failure the others cannot see, or that one signal being wrong; both deserve a person.
Signals here are the section-6 detectors (independent code paths). In the course the signals were judge, answer_check, injection_check."""
from labkit import make_runs
import detectors

runs = make_runs(500, seed=7, inject={"malformed": 0.03, "loop": 0.02, "halluc": 0.02, "truncated": 0.04})
queue = []
for r in runs:
    sig = [n for n, d in detectors.ALL.items() if d(r)]
    if sig:
        queue.append((len(sig), r["run_id"], sig))
queue.sort()
from collections import Counter
print(f"{len(queue)} runs flagged; runs by number of agreeing signals: {dict(sorted(Counter(n for n, _, _ in queue).items()))}")
print("queue order = fewest agreeing signals first")
for n, rid, sig in queue[:4]:
    print(f"  signals={n}  {rid}  {sig}")
print("  ...")
for n, rid, sig in queue[-2:]:
    print(f"  signals={n}  {rid}  {sig}")
