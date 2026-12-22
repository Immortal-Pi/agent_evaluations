"""8.2: find the run a user complains about, with no trace id. Narrow with filters; generous on time."""
from labkit import make_runs

runs = make_runs(200, seed=7)
target = runs[120]
t0 = target["spans"][0]["start_s"]
print(f"complaint: user {target['user']} asked about '{target['feature']}' around t={t0:.0f}s")
step1 = [r for r in runs if r["feature"] == target["feature"] and abs(r["spans"][0]["start_s"] - t0) < 1800]
step2 = [r for r in step1 if r["user"] == target["user"]]
print(f"all runs: {len(runs)} | same feature in a 1 h window: {len(step1)} | and same user: {len(step2)}")
print("candidates:", [r["run_id"] for r in step2], "| the real one:", target["run_id"], "| found:", target["run_id"] in [r["run_id"] for r in step2])
