"""6.6: a graceful fallback hides the truth. Every run below 'succeeds' and returns an answer.
Only a span attribute (tool.fallback_used) says the search found nothing and the agent kept guessing."""
from labkit import make_runs

runs = make_runs(300, seed=7, inject={"loop": 0.04})
hidden = [r for r in runs if any(s["attrs"].get("tool.fallback_used") for s in r["spans"])]
print(f"runs that returned an answer: {len(runs)} (root span errors: {sum(r['spans'][0]['status'] == 'ERROR' for r in runs)})")
print(f"runs that used the fallback:  {len(hidden)}")
print("example answer the user saw:  ", hidden[0]["answer"] if hidden else None)
