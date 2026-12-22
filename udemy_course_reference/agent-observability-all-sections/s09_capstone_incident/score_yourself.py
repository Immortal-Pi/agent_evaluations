"""9.6: now (and only now) compare your diagnosis to the seeded truth."""
from collections import Counter
from incident import runs
print("seeded faults:", dict(Counter(f for r in runs for f in r["faults"])))
