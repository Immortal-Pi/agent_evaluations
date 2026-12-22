# Exercise: a fourth bug

Add `"loop": 0.02` to `BUGS` in `incident.py`. Without reading `run["faults"]`, find the new problem using only trace data
(hint: count tool calls per run) and write `solution_find_loop.py` that prints how many runs have 6 or more tool calls.

Proof: the number printed matches `score_yourself.py`'s count for `loop`. Solution: `solution_find_loop.py`.
