# Exercise: a tail sampler with a budget

`sampling_demo.py` keeps every error and every slow run plus 10% of the rest. Change it so the total kept is
at most 150 runs out of the 1000, while still keeping every error run. Print how many slow runs you had to drop.

Proof it worked: `kept <= 150`, `error runs kept == total error runs`. Solution: `solution_budgeted_tail.py`.
