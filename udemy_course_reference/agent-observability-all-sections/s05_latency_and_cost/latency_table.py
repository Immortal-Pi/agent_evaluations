"""5.1 - 5.3: where the time goes by span type, and why the average lies (p50/p95/p99)."""
import statistics as st
from labkit import make_runs

runs = make_runs(400, seed=7, inject={"slow_fetch": 0.06})
by = {}
for r in runs:
    for s in r["spans"]:
        by.setdefault(s["name"].split(".")[0] if s["name"].startswith(("llm", "tool")) else s["name"], []).append(s["dur_ms"])
pct = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(p / 100 * len(xs)))]
print(f"{'type':<18}{'n':>5}{'mean':>10}{'p50':>10}{'p95':>10}{'p99':>10}{'max':>10}  (ms)")
for k, v in sorted(by.items()):
    print(f"{k:<18}{len(v):>5}{st.mean(v):>10.1f}{pct(v,50):>10.1f}{pct(v,95):>10.1f}{pct(v,99):>10.1f}{max(v):>10.1f}")
f = [s["dur_ms"] for r in runs for s in r["spans"] if s["name"] == "tool.fetch"]
print(f"\ntool.fetch: mean {st.mean(f):.1f} ms looks harmless; p50 {pct(f,50):.1f} ms; max {max(f):.1f} ms")
