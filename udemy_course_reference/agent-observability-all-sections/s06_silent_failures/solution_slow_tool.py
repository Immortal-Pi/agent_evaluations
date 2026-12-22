from labkit import make_runs


def slow_tool(run, limit_ms=100):
    for s in run["spans"]:
        if s["name"].startswith("tool.") and s["dur_ms"] > limit_ms:
            return f"{s['name']} took {s['dur_ms']:.0f} ms"


runs = make_runs(500, seed=7, inject={"slow_fetch": 0.05})
flagged = [r for r in runs if slow_tool(r)]
print("flagged:", len(flagged), "| seeded slow_fetch:", sum("slow_fetch" in r["faults"] for r in runs))
