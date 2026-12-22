# Section 9: Capstone incident (three bugs, no hints)

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`. Offline, on labkit's seeded simulation (section 1 README).
This is a re-creation of the lecture incident's three faults (a fixed-sleep slow tool, a truncated document that triggers an extra sub-agent call,
and a cost roll-up that silently drops the sub-agent). **The figures in the lectures (for example "6 of 204 runs, median under-report 29.7%")
were measured on the real agent against a live backend. The numbers below come from the simulation and are different.** The techniques are the same.

Do it in order. Run `incident.py`, try to diagnose each bug yourself from trace data only, then compare with the scripts, then `score_yourself.py`.

| Lecture | File |
|---|---|
| 9.1 The setup | `incident.py` |
| 9.2 Bug one from the trace alone | `tool_latency.py` |
| 9.3 Bug two: a red herring in the latency data | `eliminate.py` |
| 9.4 Bug three: no error at all | `check_invariants.py` |
| 9.5 The fix, verified by re-tracing | `verify_fix.py` |
| 9.6 Postmortem | `score_yourself.py` |

## Run

```
$ python incident.py
400 runs, none raised an error. Ask three questions: why is the p99 slow, why is the median run longer than it should be, why does the bill not add up?
(the seeded faults are recorded in run['faults'] but your diagnosis scripts must not read them; they only score you at the end)
```
```
$ python tool_latency.py
tool.fetch n=400  median 0.10 ms  max 400.00 ms  ratio 4,000x
<1 ms: 374   >=350 ms: 26   in between: 0
two clusters and an empty gap = a code path (e.g. a fixed sleep), not load. Load gives a smooth tail.
```
```
$ python eliminate.py
mean run 4348 ms vs 4254 ms for a clean run: excess 94 ms per run
suspect 1, the slow fetch, explains 26 ms (28% of the excess); residual 68 ms
sub-agent calls per run: clean runs 1.00, all runs 1.08
suspect 2, extra summariser calls, explains 82 ms; 31 runs call it twice and 31/31 of them had a cut-off document
```
```
$ python check_invariants.py
16 of 400 runs report a cost that is not the sum of their LLM spans
median under-report: 25.9%
example: ('1789000005_ok', 0.00016725, 0.00022349999999999998)
what they have in common: the missing amount equals the sub-agent's LLM span cost -> True
```
```
$ python verify_fix.py
before: fetch max  400.0 ms | cost mismatches 16 | mean run 4348 ms | sub-agent calls/run 1.08
after : fetch max    0.1 ms | cost mismatches 0 | mean run 4205 ms | sub-agent calls/run 1.00
```
```
$ python score_yourself.py
seeded faults: {'cost_rollup': 16, 'slow_fetch': 26, 'truncated': 31}
```

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_find_loop.py
runs with >= 6 tool calls: 7 | seeded loop: 7
```
