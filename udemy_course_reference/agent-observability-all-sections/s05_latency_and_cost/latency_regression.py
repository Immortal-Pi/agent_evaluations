"""5.5: catch a seeded latency regression by comparing a baseline window to a new window."""
import statistics as st
from labkit import make_runs

def p95(runs):
    d = sorted(r["spans"][0]["dur_ms"] for r in runs)
    return d[int(0.95 * len(d))], st.median(d)

base = make_runs(300, seed=1)
new = make_runs(300, seed=2, inject={"truncated": 0.30})   # the regression: tool returns cut-off docs, sub-agent runs twice
(b95, bmed), (n95, nmed) = p95(base), p95(new)
print(f"baseline  median {bmed:.0f} ms  p95 {b95:.0f} ms")
print(f"new       median {nmed:.0f} ms  p95 {n95:.0f} ms   ({(n95 / b95 - 1) * 100:+.1f}% on p95)")
print("ALERT: p95 regressed more than 10%" if n95 > 1.10 * b95 else "ok")
extra = lambda rs: sum(1 for r in rs for s in r["spans"] if s["name"] == "subagent.summarise") / len(rs)
print(f"sub-agent calls per run: baseline {extra(base):.2f}, new {extra(new):.2f}  <- the cause, visible only in the trace shape")
