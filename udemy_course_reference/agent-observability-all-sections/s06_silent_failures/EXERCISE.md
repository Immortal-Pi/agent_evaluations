# Exercise: write the detector for a new failure

Add `slow_tool(run, limit_ms=100)` to `detectors.py`: it returns a reason string when any `tool.*` span takes longer than `limit_ms`.
Run it over `make_runs(500, seed=7, inject={"slow_fetch": 0.05})`.

Proof: the number it flags equals the number of runs whose `faults` contain `"slow_fetch"`. Solution: `solution_slow_tool.py`.
