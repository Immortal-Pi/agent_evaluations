import random
from labkit import make_runs

runs = make_runs(1000, seed=11, inject={"malformed": 0.04, "slow_fetch": 0.03})
rnd = random.Random(1)
is_err = lambda r: any(s["status"] == "ERROR" for s in r["spans"])
is_slow = lambda r: any(s["name"] == "tool.fetch" and s["dur_ms"] > 100 for s in r["spans"])
BUDGET = 150
kept = [r for r in runs if is_err(r)]                         # errors first, always
slow = [r for r in runs if is_slow(r) and not is_err(r)]
rest = [r for r in runs if not is_err(r) and not is_slow(r)]
rnd.shuffle(slow); rnd.shuffle(rest)
room = BUDGET - len(kept)
kept += slow[:room]
room = BUDGET - len(kept)
kept += rest[:max(room, 0)]
errs = sum(map(is_err, runs))
print(f"kept={len(kept)} (budget {BUDGET}), error runs kept {sum(map(is_err, kept))}/{errs}, slow runs dropped {max(len(slow) - (BUDGET - errs), 0)}")
