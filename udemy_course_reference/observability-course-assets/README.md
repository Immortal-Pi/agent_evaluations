# Agent Observability & Tracing for Production LLM Systems

Source for the traced agent this course builds and reads traces from. Real
OpenTelemetry, real OTLP export, a real local Arize Phoenix instance. No
mocked spans anywhere.

## What this is

A four-step tool-calling agent — `classify -> weather_tool -> unit_convert ->
synthesize` — instrumented so every step is its own span, exported over
OTLP/HTTP to Phoenix. It can be run normally or with `--seed-failure`, which
truncates the tool's JSON response. That second mode is the whole point of the
course: the tool errors, and the agent still returns a confident, correct-
looking answer. Only the trace records what actually happened.

## Requirements

- Python 3.10+
- `pip install openai python-dotenv opentelemetry-sdk opentelemetry-exporter-otlp-proto-http`
- A running Phoenix: `docker run -d -p 6006:6006 -p 4317:4317 --name obs-phoenix arizephoenix/phoenix:latest`
- An `OPENAI_API_KEY` in a `.env` beside the scripts

## Contents

- `agent/minimal_first_span.py` — the minimal traced function from lecture 1.4.
  One function, one span, one real API call. Start here.
- `agent/traced_agent.py` — the full four-step agent from lecture 1.5 onward,
  with `--seed-failure` for the incident read in lecture 3.3.
- `agent/run_log.txt` — the real console output of four runs (three clean, one
  seeded), including the exact durations and token counts quoted on screen.
- `CURRICULUM.md` — what is built, and what is still short or missing.

## Running it

```bash
python agent/minimal_first_span.py            # one span, then open localhost:6006
python agent/traced_agent.py                  # a clean four-span run
python agent/traced_agent.py --seed-failure   # the incident read in 3.3
```

## What the log actually says

`run_log.txt` is not decoration — every number quoted in lecture 3.3 is read
off it. The seeded run `1788146958_fail` shows `weather_tool` at 10.1 ms with
`status=ERROR` and a truncated `raw='{"temp_f": 72, "cond'`, and the same run
still answering "The current temperature in Boston is 22.2°C." That gap is the
course's thesis in one file.
