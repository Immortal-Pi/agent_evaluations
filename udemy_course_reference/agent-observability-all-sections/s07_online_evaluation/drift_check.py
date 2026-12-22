"""7.4: detect drift in a rate over RUN time. Bucket runs in order, compare each bucket to the baseline bucket's rate.
Here the seeded drift is a rise in truncated documents halfway through the stream."""
import math
from labkit import make_runs
import detectors

runs = make_runs(300, seed=1, inject={"truncated": 0.03}) + make_runs(300, seed=2, inject={"truncated": 0.15})
B = 100
buckets = [runs[i:i + B] for i in range(0, len(runs), B)]
rate = lambda b: sum(bool(detectors.truncated(r)) for r in b) / len(b)
base = rate(buckets[0])
print(f"baseline bucket truncated rate {base:.2f}")
for i, b in enumerate(buckets):
    p = rate(b)
    z = (p - base) / math.sqrt(max(base * (1 - base), 1e-4) / B)
    print(f"runs {i * B:>3}-{i * B + B - 1:<3} rate {p:.2f}  z={z:+.1f}  {'DRIFT' if z > 3 else 'ok'}")
