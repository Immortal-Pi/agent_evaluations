# Exercise: fit a retention policy into a budget

With 5,000,000 runs/day you want storage under $5/month at $0.023/GB-month, keeping 30 days of history.
Find the largest sampling fraction (to 2 decimals) that fits, using `storage_budget.py` logic.

Proof: your script prints a fraction `f` such that the cost at `f` is under $5 and at `f + 0.01` is over $5.
Solution: `solution_fit_budget.py`.
