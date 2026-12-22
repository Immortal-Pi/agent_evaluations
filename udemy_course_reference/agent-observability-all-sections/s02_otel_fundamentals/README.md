# Section 2: OpenTelemetry fundamentals

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0 opentelemetry-exporter-otlp-proto-http==1.44.0 opentelemetry-exporter-otlp-proto-grpc==1.44.0 openinference-instrumentation-openai==0.1.57 opentelemetry-instrumentation-openai==0.62.3 openai`.
Everything in this folder except `reference_needs_backend/` runs offline. Files in `reference_needs_backend/` export to a
collector or Arize Phoenix on `localhost:6006` / `:4317` and were **not run for this kit** (no backend here): they are the code the lectures show.

| Lecture | File |
|---|---|
| 2.2 The data model / 2.3 Installing the SDK | `otel_min_setup.py` |
| 2.4 Manual instrumentation | `reference_needs_backend/manual_span.py` (needs a backend) |
| 2.5 / 2.6 Auto-instrumentation | `auto_instrument.py` |
| 2.7 Context propagation across async calls | `ctx_test.py` (the break), `ctx_fix.py` (the fix) |
| 2.8 Exporters, HTTP vs gRPC | `reference_needs_backend/http_exporter.py`, `grpc_exporter.py` (need a backend) |
| 2.9 / 2.10 Sampling | `sampling_demo.py` (labkit simulation) |
| 2.11 Common setup mistakes | `reference_needs_backend/flush_demo.py` (needs a backend) |

## Run

1. SDK setup, one span printed to the console (ids and times differ on every run):

```
$ python otel_min_setup.py 2>&1 | head -8
hello from inside a real span
{
    "name": "first_span",
    "context": {
        "trace_id": "0x61a5d8660a2db1d74128961ea4981f86",
        "span_id": "0xe4ac7bb835bc305a",
        "trace_state": "[]"
    },
```

2. Context propagation. A raw thread loses the parent; the fix copies the context in:

```
$ python ctx_test.py
parent process_request  trace=0fdff615 span=0d122c88ca217c36
  fetch_users            trace=0fdff615  parent=0d122c88ca217c36
  fetch_orders           trace=0fdff615  parent=0d122c88ca217c36
  thread_no_context      trace=c3e76430  parent=NO PARENT
```
```
$ python ctx_fix.py
parent process_request  trace=d991ab86 span=cee73a133320868a
  thread_WITH_context    trace=d991ab86  parent=cee73a133320868a
```

3. Auto-instrumentation hooks (no API call is made):

```
$ python auto_instrument.py
OpenInference instrumented: True
OpenLLMetry instrumented:   True
```

4. Sampling (simulation, seeded):

```
$ python sampling_demo.py
runs=1000  with an error span=47  with a slow fetch=33
head 10%:  kept   95  error runs kept   4/47  slow kept   3/33
tail rule: kept  176  error runs kept  47/47  slow kept  33/33
```

## Exercise
`EXERCISE.md`, solution `solution_budgeted_tail.py`:

```
$ python solution_budgeted_tail.py
kept=150 (budget 150), error runs kept 47/47, slow runs dropped 0
```
