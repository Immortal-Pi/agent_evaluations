"""1.1 / 1.5: a tool fails, the agent answers anyway. The answer looks fine; only the trace shows it."""
import sys
from labkit import make_runs
from show_trace import show

inject = {"malformed": 1.0} if "--fail" in sys.argv else {}
run = make_runs(1, seed=3, inject=inject)[0]
show(run)
print("\nWhat the caller sees:", run["answer"])
