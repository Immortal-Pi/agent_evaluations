# Agent Observability & Tracing: student kit (Frank Robotics Lab)

One folder per course section. Each has a README (which file belongs to which lecture, exact commands, the output we got),
an EXERCISE.md and a solution. Install once: `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0 opentelemetry-exporter-otlp-proto-http==1.44.0`.

**Read this first.** `labkit.py` (copied into each section) is a small offline simulation of the course's research agent: real OpenTelemetry
SDK, same span and attribute names, but no LLM and no network, and seeded numbers. It lets you run every analysis here with no API key and no backend.
The figures quoted in the lectures were measured on the real agent against a live Phoenix backend. Code that needs an OpenAI key or a backend is
in folders named `reference_needs_...` and was **not run** for this kit. `s10/overhead_bench.py` is a real measurement.

| Folder | Lectures | What you run |
|---|---|---|
| s01_why_evals_dont_save_you | 1.1-1.5 | a span, a trace tree, a silent failure |
| s02_otel_fundamentals | 2.1-2.11 | SDK setup, context propagation bug and fix, auto-instrumentation, sampling |
| s03_standing_up_a_backend | 3.1-3.8 | Phoenix / Langfuse files (reference), storage and sampling budget |
| s04_instrumenting_a_real_agent | 4.1-4.8 | per-step spans, nesting, cost per span, naming, redaction |
| s05_latency_and_cost | 5.1-5.6 | percentiles, cost attribution, regression and budget alerts |
| s06_silent_failures | 6.1-6.7 | one detector per failure type, scored against seeded truth |
| s07_online_evaluation | 7.1-7.7 | sampled judging cost, drift, tool-call shape, review queue |
| s08_debugging_with_traces | 8.1-8.6 | read, find, diff, session view, export, the runbook |
| s09_capstone_incident | 9.1-9.6 | three seeded bugs, diagnose from traces, verify the fix |
| s10_shipping_in_a_real_team | 10.1-10.6 | measured tracing overhead, cost at scale, review checklist |
