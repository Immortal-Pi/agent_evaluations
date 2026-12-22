from labkit import make_runs

REQ = ("tool.name", "tool.args", "tool.ok")
def missing(runs):
    return [(r["run_id"], s["name"], [k for k in REQ if k not in s["attrs"]])
            for r in runs for s in r["spans"] if s["name"].startswith("tool.") and any(k not in s["attrs"] for k in REQ)]

runs = make_runs(50, seed=7)
print("missing:", missing(runs) or "none missing")
victim = next(s for s in runs[3]["spans"] if s["name"].startswith("tool."))
del victim["attrs"]["tool.ok"]
print("after deleting tool.ok from one span:", missing(runs))
