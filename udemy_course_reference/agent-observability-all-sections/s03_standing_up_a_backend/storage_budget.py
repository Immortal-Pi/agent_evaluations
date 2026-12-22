"""3.8: retention, storage cost and sampling budget, from spans measured in labkit.
Bytes per span is measured from the JSON of simulated spans (a rough proxy: real backends add indexes).
The price per GB-month is an ASSUMPTION you set with --price."""
import argparse, json, statistics
from labkit import make_runs

ap = argparse.ArgumentParser()
ap.add_argument("--runs-per-day", type=int, default=100_000)
ap.add_argument("--retention-days", type=int, default=30)
ap.add_argument("--sample", type=float, default=1.0, help="fraction of runs kept")
ap.add_argument("--price", type=float, default=0.023, help="USD per GB-month (assumption)")
a = ap.parse_args()
runs = make_runs(200, seed=7)
spans_per_run = statistics.mean(len(r["spans"]) for r in runs)
bytes_per_span = statistics.mean(len(json.dumps(s)) for r in runs for s in r["spans"])
spans_day = a.runs_per_day * a.sample * spans_per_run
gb = spans_day * a.retention_days * bytes_per_span / 1e9
print(f"measured: {spans_per_run:.1f} spans/run, {bytes_per_span:.0f} bytes/span (JSON)")
print(f"{a.runs_per_day:,} runs/day x sample {a.sample:g} x {a.retention_days} days = {gb:,.1f} GB stored")
print(f"at ${a.price}/GB-month: ${gb * a.price:,.2f}/month")
