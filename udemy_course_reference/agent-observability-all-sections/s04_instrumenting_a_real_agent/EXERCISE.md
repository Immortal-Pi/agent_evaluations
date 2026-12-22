# Exercise: enforce the tag convention

Spans of type `tool.*` must carry `tool.name`, `tool.args` and `tool.ok`. Extend `naming_check.py` (or write
`attr_check.py`) to list every `tool.*` span missing any of them across `make_runs(50, seed=7)`.
Then delete the `tool.ok` attribute from one span in memory and show that your check catches exactly that span.

Proof: first output "none missing", second output names one span. Solution: `solution_attr_check.py`.
