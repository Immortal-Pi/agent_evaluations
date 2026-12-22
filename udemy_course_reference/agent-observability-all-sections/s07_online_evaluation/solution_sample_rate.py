import zlib
from labkit import make_runs, PRICE_IN, PRICE_OUT
import detectors

runs = make_runs(1000, seed=7, inject={"malformed": 0.03, "loop": 0.02, "halluc": 0.02, "truncated": 0.04})
flag = lambda r: any(d(r) for d in detectors.ALL.values())
def jc(r):
    ch = len(r["query"]) + len(r["answer"]) + sum(len(s["attrs"].get("tool.output", "")) for s in r["spans"])
    return (ch / 4 + 80) * PRICE_IN + 40 * PRICE_OUT
prod = sum(r["spans"][0]["attrs"]["run.cost_usd"] for r in runs)
def pct(n):
    return sum(jc(r) for r in runs if zlib.crc32(r["run_id"].encode()) % 100 < n or flag(r)) / prod * 100
best = max(n for n in range(0, 101) if pct(n) < 8)
print(f"N={best}: {pct(best):.2f}%   N+1={best + 1}: {pct(best + 1):.2f}%")
