# Curriculum — Agent Observability & Tracing for Production LLM Systems

**This file reflects what is BUILT, not what was planned.** `COURSE_PLAN_DRAFT.md`
is the original proposal and has drifted: the build split its 2.5 into two
lectures (OpenInference / OpenLLMetry), added 2.10, and reordered Section 3, so
plan numbers past 2.4 no longer match delivery. Where the two disagree, this
file wins, because it is generated against `course/**/videos/*.mp4`.

Status legend: **SHIPPED** = delivered at the 950-1100 word standard
(`scripts/check_vo.py`). As of 2026-09-08 every built lecture is SHIPPED: the
17 lectures that predated the gate were all deepened and re-rendered.

## Section 1 — Why Evals Don't Save You
| # | Title | Status |
|---|---|---|
| 1.1 | An Eval Is a Photograph, Production Is a Video | SHIPPED (6.32 min, the benchmark) |
| 1.2 | The Three Pillars: Traces, Metrics, Logs | **SHIPPED (6.88 min)** |
| 1.3 | What a Span Actually Is | **SHIPPED (6.75 min)** |
| 1.4 | Setting Up Your First Traced Agent | **SHIPPED (6.02 min)** |
| 1.5 | Reading Your First Real Trace | **SHIPPED (5.81 min)** |
| 1.6 | Course Handoff | **SHIPPED (6.74 min)** |

## Section 2 — OpenTelemetry Fundamentals
| # | Title | Status |
|---|---|---|
| 2.1 | Why OTel and Not a Vendor SDK | **SHIPPED (6.28 min)** |
| 2.2 | The OTel Data Model: Traces, Spans, Attributes, Events | **SHIPPED (5.87 min)** |
| 2.3 | Installing the OTel SDK | **SHIPPED (6.53 min)** |
| 2.4 | Manual Instrumentation | **SHIPPED (5.75 min)** |
| 2.5 | Auto-Instrumentation: OpenInference | **SHIPPED (6.36 min)** |
| 2.6 | Auto-Instrumentation: OpenLLMetry | **SHIPPED (6.92 min)** |
| 2.7 | Context Propagation Across Async Calls | **SHIPPED (6.21 min)** |
| 2.8 | Exporters: OTLP over HTTP vs gRPC | **SHIPPED (6.53 min)** |
| 2.9 | Sampling: Why You Can't Trace Everything | **SHIPPED (5.98 min)** |
| 2.10 | Head-Based vs Tail-Based Sampling | **SHIPPED (6.02 min)** |
| 2.11 | Common OTel Setup Mistakes | **SHIPPED (5.97 min)** |

## Section 3 — Standing Up a Real Backend
| # | Title | Status |
|---|---|---|
| 3.1 | The Backend Landscape: Phoenix, Langfuse, Jaeger, Tempo | **SHIPPED (6.16 min)** |
| 3.2 | Standing Up Arize Phoenix with Docker | **SHIPPED (6.51 min)** |
| 3.3 | Reading a Real Incident in Phoenix | **SHIPPED (6.63 min)** |
| 3.4 | Standing Up Langfuse's Full Stack | **SHIPPED (6.74 min)** |
| 3.5 | Comparing Two Backends on the Same Trace | **SHIPPED (7.22 min)** |
| 3.6 | Self-Hosted vs Managed: The Real Tradeoffs | **SHIPPED (6.93 min)** |
| 3.7 | Securing Your Observability Backend | **SHIPPED (6.78 min)** |
| 3.8 | Retention, Storage Costs, and Sampling Budgets | **SHIPPED (6.84 min)** |

## Section 4 — Instrumenting a Real Multi-Step Agent
Built on `agent/research_agent.py`, a REAL tool-calling loop (search / fetch /
calc / summarise) that replaces the fixed 4-step `traced_agent.py`. The model
chooses the path, so span names are data, spans nest, and cost accrues across
an unpredictable number of calls.

| # | Title | Status |
|---|---|---|
| 4.1 | Building the Agent: Tool-Calling Loop from Scratch | **SHIPPED (6.76 min)** |
| 4.2 | Instrumenting Each Tool Call as Its Own Span | **SHIPPED (6.25 min)** |
| 4.3 | Instrumenting the LLM Call: Capturing Prompts and Completions | **SHIPPED (6.59 min)** |
| 4.4 | Nested Spans: Sub-Agents and Recursive Calls | **SHIPPED (6.07 min)** |
| 4.5 | Capturing Token Counts and Cost Per Span | **SHIPPED (6.15 min)** |
| 4.6 | Naming and Tagging Conventions That Don't Rot | **SHIPPED (6.76 min)** |
| 4.7 | Redacting Sensitive Data From Traces | **SHIPPED (6.79 min)** |
| 4.8 | Running the Instrumented Agent and Reading the Result | **SHIPPED (6.15 min)** |

## Section 5 — Latency and Cost Attribution
Needed VOLUME, so `run.feature` / `run.user` / `run.tenant` were added to the
agent's ROOT span and `agent/make_corpus.py` generated 40 real tagged runs.
Project now holds 463 spans / 54 research_run traces / 191 llm spans.

| # | Title | Status |
|---|---|---|
| 5.1 | Where Time Actually Goes in an LLM Call | **SHIPPED (6.06 min)** |
| 5.2 | Building a Per-Span Latency Dashboard | **SHIPPED (6.05 min)** |
| 5.3 | P50/P95/P99: Why Averages Lie | **SHIPPED (5.97 min)** |
| 5.4 | Attributing Cost to a Feature, a User, a Customer | **SHIPPED (6.82 min)** |
| 5.5 | Catching a Real Latency Regression (Seeded) | **SHIPPED (6.42 min)** |
| 5.6 | Budget Alerts: Wiring Cost Thresholds to Notifications | **SHIPPED (6.86 min)** |

## Section 6 — Catching Silent Failures
Three new flags on `agent/research_agent.py`, each RUN FOR REAL first so the
lectures rest on traces rather than description: `--malformed` (valid JSON,
wrong shape), `--retry-loop` (search always returns `{"hits":[]}`), `--stale`
(right doc_id, old numbers). **All three produce traces with ZERO error spans.**

| # | Title | Status |
|---|---|---|
| 6.1 | The Taxonomy of Silent Agent Failures | **SHIPPED (6.29 min)** |
| 6.2 | Seeding and Catching a Malformed Tool Response | **SHIPPED (6.26 min)** |
| 6.3 | Seeding and Catching an Infinite Retry Loop | **SHIPPED (6.25 min)** |
| 6.4 | Seeding and Catching a Hallucinated Tool Call | **SHIPPED (6.96 min)** |
| 6.5 | The Hardest Case: A Confidently Wrong Answer, No Error | **SHIPPED (7.16 min)** |
| 6.6 | Graceful Fallbacks That Hide the Truth | **SHIPPED (6.76 min)** |
| 6.7 | Building an Alert for "Something Broke, Nobody Saw It" | **SHIPPED (6.68 min)** |

## Section 7 — Online Evaluation and Drift Detection

| # | Title | Status |
|---|---|---|
| 7.1 | From Offline Evals to Online, Sampled Judging | **SHIPPED (7.10 min)** |
| 7.2 | Building an LLM-as-Judge on Live Traffic | **SHIPPED (6.99 min)** |
| 7.3 | Wiring the Judge Into Your Trace Pipeline | **SHIPPED (6.13 min)** |
| 7.4 | Detecting Quality Drift Over Time | **SHIPPED (6.42 min)** |
| 7.5 | Detecting Prompt Injection From Trace Patterns | **SHIPPED (7.12 min)** |
| 7.6 | False Positives: When the Judge Is Wrong | **SHIPPED (6.61 min)** |
| 7.7 | Human-in-the-Loop Review Queues | **SHIPPED (6.70 min)** |

## Section 8 — Debugging With Traces in Practice

| # | Title | Status |
|---|---|---|
| 8.1 | Reading an Unfamiliar Trace Under Time Pressure | **SHIPPED (6.70 min)** |
| 8.2 | Correlating a Trace With a User Complaint | **SHIPPED (6.37 min)** |
| 8.3 | Comparing Two Traces: Good Run vs. Bad Run | **SHIPPED (6.75 min)** |
| 8.4 | Session and User-Level Views, Not Just Single Traces | **SHIPPED (6.86 min)** |
| 8.5 | Exporting a Trace for a Bug Report | **SHIPPED (6.52 min)** |
| 8.6 | Building a Runbook From a Real Incident | **SHIPPED (6.47 min)** |

## Section 9 — Capstone Incident (Multi-Cause)

| # | Title | Status |
|---|---|---|
| 9.1 | The Setup: A Real Agent, Three Seeded Bugs, No Hints | **SHIPPED (5.97 min)** |
| 9.2 | Diagnosing Bug One From the Trace Alone | **SHIPPED (6.41 min)** |
| 9.3 | Diagnosing Bug Two: A Red Herring in the Latency Data | **SHIPPED (6.19 min)** |
| 9.4 | Diagnosing Bug Three: The One With No Error at All | **SHIPPED (6.75 min)** |
| 9.5 | The Fix, Verified by Re-Running and Re-Tracing | **SHIPPED (6.53 min)** |
| 9.6 | Postmortem: What the Trace Showed vs. What We Assumed | **SHIPPED (6.36 min)** |

## Section 10 — Shipping This in a Real Team

| # | Title | Status |
|---|---|---|
| 10.1 | Rolling Out Observability Without Breaking Prod | **SHIPPED (6.63 min)** |
| 10.2 | Who Owns This: Platform Team vs. Feature Teams | **SHIPPED (6.77 min)** |
| 10.3 | Observability as Part of Code Review | **SHIPPED (6.64 min)** |
| 10.4 | Cost of Running This at Real Scale (Measured) | **SHIPPED (6.84 min)** |
| 10.5 | What This Course Did Not Cover | **SHIPPED (6.13 min)** |
| 10.6 | Where to Go Next: Evals + Observability Together | **SHIPPED (6.20 min)** |

## Totals
- Built: **71 lectures, 460.7 min** (7.68 h), measured off the delivered mp4s
- At the standard: **71 of 71. NO SHORT LECTURES REMAIN.**
- **ALL TEN SECTIONS ARE COMPLETE.** 71 videos, 71 captions.
- `scripts/check_layout.py` refuses a tree where a video and its captions
  land in different section directories (it happened while building 4.1).
- `scripts/check_frozen.py` refuses a delivered video that holds a still
  image for more than 6s. Added after 10.4's terminal capture shipped a
  26-second still: the capture rig's paint gate passed (12.566 lit glyphs,
  real text) because a paint gate proves pixels are LIT, not that anything
  MOVES, and `check_motion.py` never saw it because that gate only looks at
  SCENES. Do not substitute ffmpeg's `freezedetect` here: it compares
  ADJACENT frames and reported a 37.6s frozen window in 1.1 whose frames at
  121s / 140s / 155s are three different images.
  Running it course-wide found 31 of 71 lectures holding a frame. ALL are
  now fixed: 71 of 71 pass, plus the promo. Three distinct causes:
    - RIG PACING. A tool's output was computed, echoed, then slept on, so
      the frame froze ~9s into a 26s slot. Every rig now STREAMS, paced to
      outlast the recording (budget = slot + gate delay + margin), and
      reveals character-wise when the output is only a few lines.
    - LOST TOOLING. Nine captures in Sections 1-4 were recorded ad hoc in
      earlier sessions and their scripts were not kept. Rebuilt as three
      reusable rigs -- `code_run_capture.sh`, `agentrun_capture.sh`,
      `docker_logs_capture.sh` -- plus five demo programs in `agent/demos/`
      that all really execute. Fidelity checked against frames pulled from
      the old clips: otel_min_setup reproduces `service.name:
      unknown_service`, manual_span reproduces `result = 108`.
    - THE ASSEMBLER started every segment at t=0, so consecutive cues from
      one clip replayed the same opening frames. Fixed with a rolling
      per-clip offset in all 70 assemblers.
  A hold in a source CLIP does not always reach the delivered lecture (the
  assembler slices to cue length), and a delivered lecture can hold even
  when every clip passes. Gate the DELIVERED artifact, never the
  intermediate -- and note the default sweep now covers `course/*.mp4` too,
  because the promo lives there and was silently skipped once.
