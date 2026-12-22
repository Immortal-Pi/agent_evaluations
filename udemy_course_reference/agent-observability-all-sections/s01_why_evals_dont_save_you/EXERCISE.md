# Exercise: find every run that "succeeded" while a tool failed

`make_runs(200, seed=7, inject={"malformed": 0.04})` makes 200 runs, some with a failed tool.
All 200 return an answer. Write `find_silent_failures.py` that prints the run ids where a span has
status `ERROR` but the root span `research_run` has status `UNSET` (no error reached the caller),
and the count.

Proof it worked: the count equals the number of runs whose `faults` list contains `"malformed"`.
A solution is in `solution_find_silent_failures.py`.
