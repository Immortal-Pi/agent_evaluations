"""2.9 / 2.10: head-based vs tail-based sampling on 1000 simulated runs where ~4% fail.
Head: decide at the first span, before you know if the run is interesting (random keep 10%).
Tail: decide after the run ends: keep every run with an error span or a slow span, plus 10% of the rest."""
import random
from labkit import make_runs

runs = make_runs(1000, seed=11, inject={"malformed": 0.04, "slow_fetch": 0.03})
rnd = random.Random(1)
bad = [r for r in runs if any(s["status"] == "ERROR" for s in r["spans"])]
slow = [r for r in runs if any(s["name"] == "tool.fetch" and s["dur_ms"] > 100 for s in r["spans"])]
head = [r for r in runs if rnd.random() < 0.10]
tail = [r for r in runs if r in bad or r in slow or rnd.random() < 0.10]
print(f"runs={len(runs)}  with an error span={len(bad)}  with a slow fetch={len(slow)}")
print(f"head 10%:  kept {len(head):4d}  error runs kept {sum(r in bad for r in head):3d}/{len(bad)}  slow kept {sum(r in slow for r in head):3d}/{len(slow)}")
print(f"tail rule: kept {len(tail):4d}  error runs kept {sum(r in bad for r in tail):3d}/{len(bad)}  slow kept {sum(r in slow for r in tail):3d}/{len(slow)}")
