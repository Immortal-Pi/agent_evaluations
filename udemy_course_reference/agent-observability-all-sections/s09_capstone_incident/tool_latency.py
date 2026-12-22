"""9.2 Bug one: a slow tool. Median vs max, and the SHAPE of the distribution: a code path, or load?"""
import statistics as st
from incident import runs

f = sorted(s["dur_ms"] for r in runs for s in r["spans"] if s["name"] == "tool.fetch")
print(f"tool.fetch n={len(f)}  median {st.median(f):.2f} ms  max {f[-1]:.2f} ms  ratio {f[-1] / st.median(f):,.0f}x")
fast, slow, mid = sum(x < 1 for x in f), sum(x >= 350 for x in f), sum(1 <= x < 350 for x in f)
print(f"<1 ms: {fast}   >=350 ms: {slow}   in between: {mid}")
print("two clusters and an empty gap = a code path (e.g. a fixed sleep), not load. Load gives a smooth tail.")
