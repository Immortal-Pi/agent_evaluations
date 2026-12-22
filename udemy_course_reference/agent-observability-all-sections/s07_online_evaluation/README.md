# Section 7: Online evaluation and drift detection

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`. The scripts in this folder run offline on labkit's
seeded simulation (section 1 README) and use the detectors from section 6.

**Not run for this kit:** `reference_needs_openai_key/` holds the real judge code from the lectures (`judge.py`, `judge_probe.py`,
`judge_writeback.py`, `judge_fp_demo.py`). They call the OpenAI API and read traces from a Phoenix backend, so they need your key and your backend.
`judge_fp_demo.py` calls the judge 30 times; do not run it without a key, it will print meaningless counts. Treat its printed numbers in lecture 7.6 as the course's measured results.

| Lecture | File |
|---|---|
| 7.1 Offline to online, sampled judging | `sample_for_judging.py` |
| 7.2 LLM-as-judge on live traffic | `reference_needs_openai_key/judge.py` (needs a key), cost estimate in `sample_for_judging.py` |
| 7.3 Judge verdict on the trace | `reference_needs_openai_key/judge_writeback.py` (needs a key and a backend) |
| 7.4 Quality drift | `drift_check.py` |
| 7.5 Prompt injection from trace patterns | `tool_call_shape_check.py` |
| 7.6 False positives | `reference_needs_openai_key/judge_fp_demo.py` (needs a key) |
| 7.7 Human review queues | `review_queue_demo.py` |

## Run

```
$ python sample_for_judging.py
runs 1000: sampled 92, flagged 106, judged 192
cost to PRODUCE all 1000 runs: $0.24161
estimated cost to judge the 192 chosen: $0.00825 (3.4% of production cost)
estimated cost to judge ALL: $0.04387 (18.2%)
```
```
$ python drift_check.py
baseline bucket truncated rate 0.04
runs   0-99  rate 0.04  z=+0.0  ok
runs 100-199 rate 0.02  z=-1.0  ok
runs 200-299 rate 0.02  z=-1.0  ok
runs 300-399 rate 0.14  z=+5.1  DRIFT
runs 400-499 rate 0.18  z=+7.1  DRIFT
runs 500-599 rate 0.18  z=+7.1  DRIFT
```
```
$ python tool_call_shape_check.py
flagged 22 of 400; seeded: 22
  1789000010_fail ['6 tool calls']
  1789000021_fail ['6 tool calls']
  1789000026_fail ['6 tool calls']
```
```
$ python review_queue_demo.py
52 runs flagged; runs by number of agreeing signals: {2: 52}
queue order = fewest agreeing signals first
  signals=2  1789000006_fail  ['malformed', 'halluc']
  signals=2  1789000015_fail  ['malformed', 'ungrounded']
  signals=2  1789000021_fail  ['malformed', 'ungrounded']
  signals=2  1789000024_fail  ['malformed', 'ungrounded']
  ...
  signals=2  1789000464_fail  ['loop', 'ungrounded']
  signals=2  1789000477_fail  ['malformed', 'halluc']
```

In this simulation the section-6 detectors overlap by construction (a cut-off document also fails the JSON check), so every flagged run has two or more agreeing signals and the queue shows little spread. With really independent signals (judge, groundedness check, tool-call shape) lonely verdicts appear, and they go first. Change the detector list in the script to see the order change.

The judge-cost percentage above is an estimate from the stated token assumptions, not a measurement; the lecture's figure was measured on live runs.

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_sample_rate.py
N=37: 7.92%   N+1=38: 8.05%
```
