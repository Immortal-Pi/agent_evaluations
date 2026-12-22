"""5.6: a budget alert. Offline version: it prints the alert instead of posting to a webhook.
Replace `notify()` with your Slack/e-mail call. Thresholds are per tenant per day."""
from collections import defaultdict
from labkit import make_runs

DAILY_BUDGET = {"acme": 0.0120, "globex": 0.0300}   # USD per day (illustrative)
runs = make_runs(300, seed=7)


def notify(msg):
    print("ALERT:", msg)


spend = defaultdict(float)
for r in runs:
    day = int(r["spans"][0]["start_s"] // 86400)
    spend[(r["tenant"], day)] += r["spans"][0]["attrs"]["run.cost_usd"]
fired = 0
for (tenant, day), usd in sorted(spend.items()):
    pct = usd / DAILY_BUDGET[tenant] * 100
    if pct >= 80:
        fired += 1
        notify(f"tenant {tenant} spent ${usd:.5f} = {pct:.0f}% of its daily budget (day {day})")
print(f"{fired} alert(s) over {len(spend)} tenant-days; spend is " + ", ".join(f"{t}: ${v:.5f}" for (t, d), v in sorted(spend.items())))
