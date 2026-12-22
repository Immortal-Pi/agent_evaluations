# Exercise: your own rollout gate

Write `solution_rollout_gate.py`: a function `ok_to_roll_out(overhead_us_per_span, spans_per_run, run_seconds)` that returns True only if tracing
adds less than 0.1% to the run time. Test it with the number from `overhead_bench.py` (case A) and spans/run from `cost_at_scale.py`,
and with the case B number to show it fails.

Proof: A passes, B fails. Solution: `solution_rollout_gate.py` (it measures A and B itself).
