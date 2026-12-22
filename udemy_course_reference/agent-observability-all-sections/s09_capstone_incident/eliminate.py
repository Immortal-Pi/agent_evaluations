"""9.3 Bug two: a red herring. The slow fetch is real, but how much of the run-time excess does it EXPLAIN?
Quantify the suspect, then look at the residual, and let the residual point at the next suspect."""
import statistics as st
from incident import runs
import detectors

dur = lambda r: r["spans"][0]["dur_ms"]
slow = lambda r: any(s["name"] == "tool.fetch" and s["dur_ms"] > 100 for s in r["spans"])
subs = lambda r: sum(s["name"] == "subagent.summarise" for s in r["spans"])
clean = [r for r in runs if not slow(r) and subs(r) == 1]
base = st.mean(dur(r) for r in clean)
excess = st.mean(dur(r) for r in runs) - base
slow_ms = st.mean(0.0 if not slow(r) else max(s["dur_ms"] for s in r["spans"] if s["name"] == "tool.fetch") for r in runs)
sub_ms = st.mean(s["dur_ms"] for r in runs for s in r["spans"] if s["name"] == "subagent.summarise")
extra_ms = st.mean(subs(r) - 1 for r in runs) * sub_ms
print(f"mean run {st.mean(dur(r) for r in runs):.0f} ms vs {base:.0f} ms for a clean run: excess {excess:.0f} ms per run")
print(f"suspect 1, the slow fetch, explains {slow_ms:.0f} ms ({slow_ms / excess * 100:.0f}% of the excess); residual {excess - slow_ms:.0f} ms")
print(f"sub-agent calls per run: clean runs 1.00, all runs {st.mean(subs(r) for r in runs):.2f}")
two = [r for r in runs if subs(r) > 1]
print(f"suspect 2, extra summariser calls, explains {extra_ms:.0f} ms; {len(two)} runs call it twice and {sum(bool(detectors.truncated(r)) for r in two)}/{len(two)} of them had a cut-off document")
