"""9.1: the incident corpus. ONE agent, THREE seeded bugs, no hints in the output. Everything else imports `runs` from here."""
from labkit import make_runs

BUGS = {"slow_fetch": 0.06, "truncated": 0.05, "cost_rollup": 0.03}
runs = make_runs(400, seed=21, inject=BUGS)
if __name__ == "__main__":
    print(f"{len(runs)} runs, none raised an error. Ask three questions: why is the p99 slow, why is the median run longer than it should be, why does the bill not add up?")
    print("(the seeded faults are recorded in run['faults'] but your diagnosis scripts must not read them; they only score you at the end)")
