"""8.4: no session id exists, so rebuild sessions: same user, gap under 300 s. Then look for what no single trace shows."""
from collections import defaultdict
from labkit import make_runs

runs = make_runs(400, seed=7, inject={"malformed": 0.05}, users=6)   # 6 users so sessions form
by = defaultdict(list)
for r in runs: by[r["user"]].append(r)
sessions = []
for u, rs in by.items():
    cur = [rs[0]]
    for r in rs[1:]:
        gap = r["spans"][0]["start_s"] - cur[-1]["spans"][0]["start_s"] - cur[-1]["spans"][0]["dur_ms"] / 1000
        if gap < 300: cur.append(r)
        else: sessions.append(cur); cur = [r]
    sessions.append(cur)
multi = [s for s in sessions if len(s) > 1]
retry = [s for s in multi if any(a["faults"] and a["feature"] == b["feature"] for a, b in zip(s, s[1:]))]
print(f"{len(runs)} runs -> {len(sessions)} sessions ({len(multi)} with 2+ runs)")
print(f"sessions where a failed run is followed by the same feature again (a user retrying): {len(retry)}")
