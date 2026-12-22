"""9.5: verify a fix by RE-TRACING against a matched baseline: same seed, same queries, fix applied (faults off)."""
import statistics as st
from labkit import make_runs
from incident import runs as before, BUGS

after = make_runs(400, seed=21, inject={})       # the "fixed" system: same seed, no seeded faults
def mx(rs): return max(s["dur_ms"] for r in rs for s in r["spans"] if s["name"] == "tool.fetch")
def mism(rs): return sum(abs(sum(s["attrs"].get("gen_ai.cost.usd", 0) for s in r["spans"]) - r["spans"][0]["attrs"]["run.cost_usd"]) > 1e-9 for r in rs)
for name, rs in (("before", before), ("after ", after)):
    print(f"{name}: fetch max {mx(rs):6.1f} ms | cost mismatches {mism(rs)} | mean run {st.mean(r['spans'][0]['dur_ms'] for r in rs):.0f} ms | sub-agent calls/run {sum(s['name'] == 'subagent.summarise' for r in rs for s in r['spans']) / len(rs):.2f}")
