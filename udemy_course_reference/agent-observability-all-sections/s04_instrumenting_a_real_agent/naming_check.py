"""4.6: naming conventions that don't rot. Every span name must start with one of: research_run, llm., tool., subagent."""
import re
from labkit import make_runs

OK = re.compile(r"^(research_run|llm\.|tool\.|subagent\.)")
bad = {s["name"] for r in make_runs(50, seed=7, inject={"halluc": 0.1}) for s in r["spans"] if not OK.match(s["name"])}
print("names breaking the convention:", sorted(bad) or "none")
