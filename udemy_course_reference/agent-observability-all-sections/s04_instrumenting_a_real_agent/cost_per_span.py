"""4.5: token counts and cost per span, and the roll-up check: does the root's cost equal the sum of its LLM spans?"""
from labkit import make_runs

run = make_runs(1, seed=5)[0]
llm = [s for s in run["spans"] if "gen_ai.cost.usd" in s["attrs"]]
for s in llm:
    a = s["attrs"]
    print(f"{s['name']:<18} in={a['gen_ai.usage.input_tokens']:>4} out={a['gen_ai.usage.output_tokens']:>3} usd={a['gen_ai.cost.usd']:.8f}")
total = sum(s["attrs"]["gen_ai.cost.usd"] for s in llm)
print(f"sum of LLM spans = {total:.8f}   root run.cost_usd = {run['spans'][0]['attrs']['run.cost_usd']:.8f}   match={abs(total - run['spans'][0]['attrs']['run.cost_usd']) < 1e-9}")
