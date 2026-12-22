"""8.3: compare a good run to a bad run of the SAME question. Payloads first, then structure, then timing."""
from labkit import make_runs

good = make_runs(1, seed=5)[0]
bad = make_runs(1, seed=5, inject={"truncated": 1.0})[0]     # identical until the tool returns a cut-off document
tools = lambda r: {s["name"]: s for s in r["spans"] if s["name"].startswith("tool.")}
print("PAYLOAD diff:")
for n, s in tools(good).items():
    o2 = tools(bad)[n]["attrs"].get("tool.output")
    if o2 != s["attrs"].get("tool.output"):
        g = s["attrs"]["tool.output"]
        print(f"  {n}: good ends {g[-25:]!r} ({len(g)} chars)\n  {' ' * len(n)}  bad  ends {o2[-25:]!r} ({len(o2)} chars)")
sg, sb = [s["name"] for s in good["spans"]], [s["name"] for s in bad["spans"]]
print("STRUCTURE diff:", [n for n in sb if sb.count(n) > sg.count(n)][:1], "appears more often in bad:", {n: (sg.count(n), sb.count(n)) for n in set(sb) if sb.count(n) != sg.count(n)})
print(f"TIMING: good {good['spans'][0]['dur_ms']:.0f} ms, bad {bad['spans'][0]['dur_ms']:.0f} ms")
