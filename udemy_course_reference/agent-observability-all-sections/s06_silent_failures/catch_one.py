"""6.2 - 6.5: seed ONE failure type into 300 runs, run its detector, and score it against the ground truth labkit recorded.
    python catch_one.py malformed|loop|halluc|ungrounded"""
import sys
from labkit import make_runs
import detectors

kind = sys.argv[1]
seed_as = {"ungrounded": "malformed"}.get(kind, kind)     # 6.5: the malformed run is also the confidently-wrong answer
runs = make_runs(300, seed=7, inject={seed_as: 0.04})
det = detectors.ALL[kind]
flagged = [r for r in runs if det(r)]
truth = [r for r in runs if seed_as in r["faults"]]
tp = [r for r in flagged if seed_as in r["faults"]]
print(f"seeded {seed_as}: {len(truth)} runs | detector '{kind}' flagged {len(flagged)} | caught {len(tp)} | false alarms {len(flagged) - len(tp)}")
for r in flagged[:2]:
    print(" ", r["run_id"], "->", det(r))
