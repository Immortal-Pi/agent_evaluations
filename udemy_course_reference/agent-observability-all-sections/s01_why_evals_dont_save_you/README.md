# Section 1: Why evals don't save you

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`. Runs offline, no API key, no GPU.

`labkit.py` is a small offline stand-in for the course agent. It uses the real OpenTelemetry SDK and the
same span and attribute names as the course agent (`research_run`, `llm.step.N`, `tool.fetch`,
`gen_ai.usage.*`). **There is no LLM and no network: durations and token counts come from a seeded random
generator**, so your output matches the output below. The numbers in the lectures were measured on the real
agent against a live backend; the numbers here are from this simulation.

| Lecture | File |
|---|---|
| 1.4 / 1.5 The real agent from the lectures (needs an OpenAI key and Phoenix; NOT run for this kit) | `reference_needs_openai_key/minimal_first_span.py`, `traced_agent.py`; `run_log.txt` is the real console output of four runs quoted on screen |
| 1.2 The three pillars | `show_trace.py` (a trace as a tree) |
| 1.3 What a span actually is | `first_span.py` (one real span, printed) |
| 1.4 Setting up your first traced agent | `first_span.py`, `labkit.py` |
| 1.1 / 1.5 Reading your first real trace | `silent_failure_demo.py` |

## Run

1. A span is a named, timed record with attributes (trace and span ids and timestamps are different on every run):

```
$ python first_span.py
hello from inside a real span
{
    "name": "first_span",
    "context": {
        "trace_id": "0x143ba71e760a3e282d7a715425ee8422",
        "span_id": "0xd77feb4221c2d88f",
        "trace_state": "[]"
    },
    "kind": "SpanKind.INTERNAL",
    "parent_id": null,
    "start_time": "2026-11-07T09:57:13.487406Z",
    "end_time": "2026-11-07T09:57:13.487421Z",
    "status": {
        "status_code": "UNSET"
    },
    "attributes": {},
    "events": [],
    "links": [],
    "resource": {
        "attributes": {
            "telemetry.sdk.language": "python",
            "telemetry.sdk.name": "opentelemetry",
            "telemetry.sdk.version": "1.44.0",
            "service.instance.id": "6a32055b-7dce-4807-a3a8-f5fcce09c0ea",
            "service.name": "unknown_service"
        },
        "schema_url": ""
    }
}
```

2. A healthy run, read as a tree:

```
$ python silent_failure_demo.py
run 1789000000_ok answer='Document about compare for account ACCT-58490.'
research_run              4670.9 ms  UNSET user=u-007
  llm.step.0                1106.6 ms  UNSET total_tokens=356 usd=7.815e-05
  tool.search                  0.2 ms  UNSET ok=True
  llm.step.1                 881.5 ms  UNSET total_tokens=228 usd=5.445e-05
  tool.fetch                   0.1 ms  UNSET ok=True truncated=False
  subagent.summarise        1397.0 ms  UNSET 
    llm.summarise             1397.0 ms  UNSET total_tokens=266 usd=5.205e-05
  llm.step.2                1285.5 ms  UNSET total_tokens=349 usd=7.44e-05

What the caller sees: Document about compare for account ACCT-58490.
```

3. The same run with the tool failure seeded (`--fail`). Look at what the caller sees and what the trace says:

```
$ python silent_failure_demo.py --fail
run 1789000000_fail answer='22.2 C'
research_run              2883.6 ms  UNSET user=u-017
  llm.step.0                 709.2 ms  UNSET total_tokens=249 usd=6.12e-05
  tool.search                  0.2 ms  UNSET ok=True
  llm.step.1                1085.5 ms  UNSET total_tokens=331 usd=6.36e-05
  tool.fetch                  10.0 ms  ERROR ok=False error=truncated JSON
  llm.step.2                1078.7 ms  UNSET total_tokens=274 usd=6.135e-05

What the caller sees: 22.2 C
```

The real agent (`reference_needs_openai_key/`) needs `pip install openai python-dotenv opentelemetry-sdk opentelemetry-exporter-otlp-proto-http`, an `OPENAI_API_KEY` in a `.env` beside the scripts, and Phoenix running (`docker run -d -p 6006:6006 -p 4317:4317 --name obs-phoenix arizephoenix/phoenix:latest`). `traced_agent.py --seed-failure` truncates the tool JSON so you can reproduce lecture 1.5. It was not run for this kit.

## Exercise
See `EXERCISE.md`. Solution: `solution_find_silent_failures.py`.

```
$ python solution_find_silent_failures.py
1789000009_fail -> 22.2 C
1789000036_fail -> 22.2 C
1789000045_fail -> 22.2 C
1789000084_fail -> 22.2 C
1789000109_fail -> 22.2 C
1789000114_fail -> 22.2 C
1789000123_fail -> 22.2 C
1789000136_fail -> 22.2 C
1789000191_fail -> 22.2 C
1789000192_fail -> 22.2 C
silent failures: 10 | runs seeded with the fault: 10
```
