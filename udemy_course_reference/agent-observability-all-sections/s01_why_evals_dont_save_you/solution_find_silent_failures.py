from labkit import make_runs

runs = make_runs(200, seed=7, inject={"malformed": 0.04})
bad = [r for r in runs
       if any(s["status"] == "ERROR" for s in r["spans"])
       and r["spans"][0]["status"] == "UNSET"]
for r in bad:
    print(r["run_id"], "->", r["answer"])
print("silent failures:", len(bad), "| runs seeded with the fault:", sum("malformed" in r["faults"] for r in runs))
