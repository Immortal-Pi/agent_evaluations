# Exercise: a cost alert per feature

`budget_alert.py` alerts per tenant. Change it to alert per **feature** instead, with a budget of $0.004 for
`summarise` and $0.006 for each other feature over the whole 300-run window, and print which feature is first to cross 100%.

Proof: your output names one feature and the run number at which its running cost first exceeds its budget.
Solution: `solution_feature_budget.py`.
