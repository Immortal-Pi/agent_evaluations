# Exercise: build the complaint filter for a different user

Pick any other run index `i` (not 120) in `make_runs(200, seed=7)` and change `find_run.py` to start from it. Report how many candidates the
filters leave with and without the user filter.

Proof: with the user filter the candidate list is never longer than without, and still contains your run. Solution: `solution_find_other.py`.
