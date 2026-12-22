# Section 8: Debugging with traces in practice

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`. Offline, on labkit's seeded simulation (section 1 README).
`RUNBOOK.md` is the real incident runbook from the course. It names scripts (`agent/find_run.py`, `diff_traces.py`, ...) that query a live
Phoenix backend: those are the course's own versions and were not run for this kit. The scripts in THIS folder implement the same steps
on simulated runs so you can run them with no backend. The figures quoted inside `RUNBOOK.md` (for example "195 -> 4") were measured on the real agent, not here.

| Lecture | File |
|---|---|
| 8.1 Reading an unfamiliar trace | `read_trace.py` |
| 8.2 Correlating a trace with a user complaint | `find_run.py` |
| 8.3 Good run vs bad run | `diff_traces.py` |
| 8.4 Session and user-level views | `sessions.py` |
| 8.5 Exporting a trace for a bug report | `export_trace.py` |
| 8.6 A runbook from a real incident | `RUNBOOK.md` |

## Run

```
$ python read_trace.py
1. asked   : Find the compare note for ACCT-90443 (contact jo9@example.com)
   answered: 22.2 C
2. total 3421 ms (the ROOT span's duration, not max(end)-min(start) of a flat list)
   by direct child type: {'llm': 3411, 'tool': 10}
3. shape   : llm calls 3 | tool calls 2
4. errors LAST:
   tool.fetch truncated JSON; what ran AFTER it: ['llm.step.2']
```
```
$ python find_run.py
complaint: user u-009 asked about 'summarise' around t=4600s
all runs: 200 | same feature in a 1 h window: 41 | and same user: 2
candidates: ['1789000120_ok', '1789000128_ok'] | the real one: 1789000120_ok | found: True
```
```
$ python diff_traces.py
PAYLOAD diff:
  tool.fetch: good ends 'for account ACCT-95463."}' (86 chars)
              bad  ends '"Document about compare f' (60 chars)
STRUCTURE diff: ['llm.summarise'] appears more often in bad: {'subagent.summarise': (1, 2), 'llm.summarise': (1, 2)}
TIMING: good 4021 ms, bad 4750 ms
```
```
$ python sessions.py
400 runs -> 63 sessions (52 with 2+ runs)
sessions where a failed run is followed by the same feature again (a user retrying): 5
```
```
$ python export_trace.py
raw dump 4,382 bytes -> redacted summary 1,588 bytes; removed {'email': 1, 'account': 4}
kept doc ids and span names: they are the vocabulary of the bug
```

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_find_other.py
run 30: window 35 -> with user 4; contains the real run: True
run 77: window 37 -> with user 4; contains the real run: True
run 150: window 38 -> with user 2; contains the real run: True
```
