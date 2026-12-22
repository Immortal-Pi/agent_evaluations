# Exercise: move the judge sample rate to hit a budget

With `sample_for_judging.py`, find the largest deterministic sample rate (whole percent, `% 100 < N`) such that judging the chosen runs
(sampled + flagged) is estimated to cost less than 8% of the cost of producing the runs.

Proof: print N, and the percentage at N and at N+1. Solution: `solution_sample_rate.py`.
