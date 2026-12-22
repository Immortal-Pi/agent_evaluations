# Section 10: Shipping this in a real team

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0 opentelemetry-exporter-otlp-proto-http==1.44.0`. Offline.
`overhead_bench.py` is a REAL measurement on your machine (no simulation); `cost_at_scale.py` uses labkit's simulated spans and illustrative prices
(section 1 README). The lecture's figures (for example 16.90 us/span, 1,001x) were measured on the real agent on another machine: expect
different absolute numbers here and a similar shape.

| Lecture | File |
|---|---|
| 10.1 Rolling out without breaking prod | `overhead_bench.py`, `solution_rollout_gate.py` |
| 10.2 Who owns this | `REVIEW_CHECKLIST.md` (last line) |
| 10.3 Observability in code review | `REVIEW_CHECKLIST.md` |
| 10.4 Cost at real scale | `cost_at_scale.py` |
| 10.5 / 10.6 What this course did not cover, where next | (no code) |

## Run

```
$ python overhead_bench.py
A BatchSpanProcessor             19.1 us/span
B SimpleSpanProcessor+2ms      2199.7 us/span   (115x the batch processor)
C dead collector, hot path       19.6 us/span   (unaffected)
  force_flush() blocked          0.92 s        (this is the shutdown cost of a dead collector)
Transient error HTTPConnectionPool(host='127.0.0.1', port=9): Max retries exceeded with url: /v1/traces (Caused by NewConnectionError("HTTPConnection(host='127.0.0.1', port=9): Failed to establish a new connection: [Errno 111] Connection refused")) encountered while exporting span batch, retrying in 0.90s.
Failed to export span batch due to timeout, max retries or shutdown.
```

(Timings change on every run and on every machine; the two "Transient error" lines come from the deliberately dead collector.)
```
$ python cost_at_scale.py
1,000,000 runs/day: 8.0 spans/run, 437 bytes/span, $0.000237/run
inference $7,119/month   storing every span (105 GB retained) $2.41/month   ratio 2,953x
storage is not the cost that hurts; the engineers and the backend servers are (not modelled here)
```

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_rollout_gate.py
A batch      19.1 us/span -> ok_to_roll_out = True
B simple   2198.6 us/span -> ok_to_roll_out = False
```
