# Section 5: Latency and cost attribution

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`. All scripts run offline on labkit's seeded simulation
(section 1 README: no LLM, no network; durations and token counts are simulated, prices are illustrative at 0.15 / 0.60 USD per million tokens).
The numbers the lectures quote were measured on the real agent; yours here come from the simulation and will differ.

| Lecture | File |
|---|---|
| 5.1 Where time goes in an LLM call / 5.2 Per-span latency dashboard | `latency_table.py` |
| 5.3 P50/P95/P99: why averages lie | `latency_table.py` (last line) |
| 5.4 Cost per feature, user, customer | `cost_attribution.py` |
| 5.5 A seeded latency regression | `latency_regression.py` |
| 5.6 Budget alerts | `budget_alert.py` |

## Run

```
$ python latency_table.py
type                  n      mean       p50       p95       p99       max  (ms)
llm                1600    1040.8    1026.1    1366.2    1394.5    1400.0
research_run        400    4187.3    4187.9    4895.7    5212.6    5342.8
subagent.summarise  400    1040.7    1038.5    1364.6    1395.5    1397.6
tool                800      12.1       0.2       0.2     400.0     400.0

tool.fetch: mean 24.1 ms looks harmless; p50 0.1 ms; max 400.0 ms
```
```
$ python cost_attribution.py
by feature: lookup: 141 runs $0.03372  compare: 140 runs $0.03306  summarise: 119 runs $0.02818
by tenant: acme: 208 runs $0.04937  globex: 192 runs $0.04559
by user: u-006: 28 runs $0.00655  u-004: 26 runs $0.00622  u-015: 25 runs $0.00615
total for 400 runs: $0.09496  (illustrative prices, see labkit.py)
```
```
$ python latency_regression.py
baseline  median 4188 ms  p95 4852 ms
new       median 4407 ms  p95 5799 ms   (+19.5% on p95)
ALERT: p95 regressed more than 10%
sub-agent calls per run: baseline 1.00, new 1.30  <- the cause, visible only in the trace shape
```
```
$ python budget_alert.py
ALERT: tenant acme spent $0.03625 = 302% of its daily budget (day 0)
ALERT: tenant globex spent $0.03494 = 116% of its daily budget (day 0)
2 alert(s) over 2 tenant-days; spend is acme: $0.03625, globex: $0.03494
```

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_feature_budget.py
first feature over budget (feature, run number, USD): ('lookup', 66, 0.0062098499999999985)
{'lookup': 0.02614, 'compare': 0.02422, 'summarise': 0.02082}
```
