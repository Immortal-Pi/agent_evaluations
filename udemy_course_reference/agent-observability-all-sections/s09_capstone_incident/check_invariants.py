"""9.4 Bug three: no error, no slow span, no anomaly. Check what the numbers SHOULD be: root cost == sum of LLM span costs."""
import statistics as st
from incident import runs

bad = []
for r in runs:
    total = sum(s["attrs"].get("gen_ai.cost.usd", 0) for s in r["spans"])
    rep = r["spans"][0]["attrs"]["run.cost_usd"]
    if abs(total - rep) > 1e-9: bad.append((r["run_id"], rep, total))
print(f"{len(bad)} of {len(runs)} runs report a cost that is not the sum of their LLM spans")
print(f"median under-report: {st.median((t - rp) / t * 100 for _, rp, t in bad):.1f}%")
print("example:", bad[0])
print("what they have in common: the missing amount equals the sub-agent's LLM span cost ->", all(abs((t - rp) - [s for s in next(x for x in runs if x['run_id'] == i)['spans'] if s['name'] == 'llm.summarise'][0]['attrs']['gen_ai.cost.usd']) < 1e-9 for i, rp, t in bad[:5]))
