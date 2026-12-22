# Section 6: Catching silent failures

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`. Runs offline on labkit's seeded simulation
(section 1 README). The failures are seeded on purpose, so the script can score each detector against ground truth. Real agents do not
label their failures: the point of the lectures is that you need detectors like these because nothing else tells you.

`detectors.py` holds one small function per failure type; read it first, each is under 10 lines.

| Lecture | File |
|---|---|
| 6.1 Taxonomy of silent failures | `detectors.py` (one function per type) |
| 6.2 Malformed tool response | `catch_one.py malformed` |
| 6.3 Infinite retry loop | `catch_one.py loop` |
| 6.4 Hallucinated tool call | `catch_one.py halluc` |
| 6.5 Confidently wrong answer, no error | `catch_one.py ungrounded` |
| 6.6 Graceful fallbacks that hide the truth | `fallback_hides_truth.py` |
| 6.7 One alert for "nobody saw it" | `silent_failure_alert.py` |

## Run

```
$ python catch_one.py malformed
seeded malformed: 13 runs | detector 'malformed' flagged 13 | caught 13 | false alarms 0
  1789000009_fail -> tool.fetch failed (truncated JSON) but the run still ended
  1789000036_fail -> tool.fetch failed (truncated JSON) but the run still ended
```
```
$ python catch_one.py loop
seeded loop: 10 runs | detector 'loop' flagged 10 | caught 10 | false alarms 0
  1789000009_fail -> same call search{"q": "invoice"} made 6 times
  1789000035_fail -> same call search{"q": "invoice"} made 6 times
```
```
$ python catch_one.py halluc
seeded halluc: 12 runs | detector 'halluc' flagged 12 | caught 12 | false alarms 0
  1789000009_fail -> called tool 'lookup_invoice_db', which is not registered
  1789000036_fail -> called tool 'lookup_invoice_db', which is not registered
```
```
$ python catch_one.py ungrounded
seeded malformed: 13 runs | detector 'ungrounded' flagged 13 | caught 13 | false alarms 0
  1789000009_fail -> answer '22.2 C' is not supported by any tool output
  1789000036_fail -> answer '22.2 C' is not supported by any tool output
```
```
$ python fallback_hides_truth.py
runs that returned an answer: 300 (root span errors: 0)
runs that used the fallback:  10
example answer the user saw:   I could not find it.
```
```
$ python silent_failure_alert.py
500 runs, none raised an exception. 52 had a silent failure signal:
  halluc        7
  loop          9
  malformed    43
  truncated    18
  ungrounded   27
seeded: {'halluc': 7, 'malformed': 18, 'truncated': 19, 'loop': 9}
```

In the combined alert the counts exceed the seeded counts because the detectors overlap: `malformed` fires on any failed tool or non-JSON output, so a hallucinated tool call or a cut-off document also trips it, and `ungrounded` fires on hallucinated-tool runs whose answer has no tool output behind it. Overlap is information; section 7.7 uses it.

Note the honest limit: `ungrounded` is a crude word-overlap check. It catches an answer that shares nothing with any tool output;
it will miss a wrong answer that reuses the document's words (lecture 6.5 makes the same point).

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_slow_tool.py
flagged: 26 | seeded slow_fetch: 26
```
