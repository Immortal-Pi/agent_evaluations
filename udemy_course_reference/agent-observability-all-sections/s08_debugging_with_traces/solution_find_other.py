from labkit import make_runs

runs = make_runs(200, seed=7)
for i in (30, 77, 150):
    t = runs[i]; t0 = t["spans"][0]["start_s"]
    w = [r for r in runs if r["feature"] == t["feature"] and abs(r["spans"][0]["start_s"] - t0) < 1800]
    u = [r for r in w if r["user"] == t["user"]]
    print(f"run {i}: window {len(w)} -> with user {len(u)}; contains the real run: {t in u}")
