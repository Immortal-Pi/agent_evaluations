"""7.1 / 7.2: online judging is sampled. Keep a deterministic 10% of runs (hash of run id) PLUS every run a detector flagged.
Cost of the judge is ESTIMATED: judge input = (query + tool outputs + answer) chars / 4 tokens + 80 prompt tokens, output 40 tokens,
at the same illustrative prices as labkit. Change JUDGE_* to your real judge."""
import zlib
from labkit import make_runs, PRICE_IN, PRICE_OUT
import detectors

runs = make_runs(1000, seed=7, inject={"malformed": 0.03, "loop": 0.02, "halluc": 0.02, "truncated": 0.04})
JUDGE_PROMPT, JUDGE_OUT = 80, 40


def flagged(r):
    return any(d(r) for d in detectors.ALL.values())


def sampled(r):
    return zlib.crc32(r["run_id"].encode()) % 100 < 10


chosen = [r for r in runs if sampled(r) or flagged(r)]


def judge_cost(r):
    chars = len(r["query"]) + len(r["answer"]) + sum(len(s["attrs"].get("tool.output", "")) for s in r["spans"])
    return (chars / 4 + JUDGE_PROMPT) * PRICE_IN + JUDGE_OUT * PRICE_OUT


run_cost = sum(r["spans"][0]["attrs"]["run.cost_usd"] for r in runs)
print(f"runs {len(runs)}: sampled {sum(map(sampled, runs))}, flagged {sum(map(flagged, runs))}, judged {len(chosen)}")
print(f"cost to PRODUCE all {len(runs)} runs: ${run_cost:.5f}")
print(f"estimated cost to judge the {len(chosen)} chosen: ${sum(map(judge_cost, chosen)):.5f} ({sum(map(judge_cost, chosen)) / run_cost * 100:.1f}% of production cost)")
print(f"estimated cost to judge ALL: ${sum(map(judge_cost, runs)):.5f} ({sum(map(judge_cost, runs)) / run_cost * 100:.1f}%)")
