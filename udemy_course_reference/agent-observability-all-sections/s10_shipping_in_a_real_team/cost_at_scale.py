"""10.4: inference cost vs trace storage cost at real scale. Spans/run and bytes/span come from labkit (simulated), LLM cost per run from
labkit's illustrative prices. STORAGE_PER_GB_MONTH and RUNS_PER_DAY are assumptions you change."""
import json, statistics as st
from labkit import make_runs

RUNS_PER_DAY, STORAGE_PER_GB_MONTH, DAYS = 1_000_000, 0.023, 30
runs = make_runs(300, seed=7)
spr = st.mean(len(r["spans"]) for r in runs)
bps = st.mean(len(json.dumps(s)) for r in runs for s in r["spans"])
usd_run = st.mean(r["spans"][0]["attrs"]["run.cost_usd"] for r in runs)
inference = usd_run * RUNS_PER_DAY * DAYS
gb = RUNS_PER_DAY * DAYS * spr * bps / 1e9
storage = gb * STORAGE_PER_GB_MONTH
print(f"{RUNS_PER_DAY:,} runs/day: {spr:.1f} spans/run, {bps:.0f} bytes/span, ${usd_run:.6f}/run")
print(f"inference ${inference:,.0f}/month   storing every span ({gb:,.0f} GB retained) ${storage:,.2f}/month   ratio {inference / storage:,.0f}x")
print("storage is not the cost that hurts; the engineers and the backend servers are (not modelled here)")
