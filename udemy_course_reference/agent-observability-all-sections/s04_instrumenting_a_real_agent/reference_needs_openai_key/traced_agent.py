#!/usr/bin/env python3
"""A real 4-step agent, instrumented with OpenTelemetry, calling the real
OpenAI API, exporting spans to a local Phoenix instance (OTLP/HTTP).

Steps: classify -> weather_tool -> unit_convert -> synthesize

Usage:
  python traced_agent.py [--seed-failure]
"""
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")

SEED_FAILURE = "--seed-failure" in sys.argv

resource = Resource.create({"service.name": "llm-agent-observability"})
provider = TracerProvider(resource=resource)
# THE ONE VENDOR-SPECIFIC LINE (experiment 2.1). Everything else in this file is
# written against the open standard. Point OTEL_ENDPOINT somewhere else and the
# identical instrumentation feeds a different backend; OTEL_HEADERS carries the
# auth some backends need (Langfuse wants Basic <base64 pk:sk>).
#
# Semicolons fan the SAME spans out to several backends at once (experiment 3.5):
#   OTEL_ENDPOINT="http://a/v1/traces;http://b/v1/traces"
# OTEL_HEADERS takes one group per endpoint, also semicolon-separated, and
# commas still separate the header pairs inside a group. An empty group means
# that backend needs no auth. A provider can hold any number of span
# processors, so one recorded span is handed to each exporter in turn -- same
# trace id, same span ids, no second run.
_endpoints = [
    e.strip()
    for e in os.environ.get("OTEL_ENDPOINT", "http://localhost:6006/v1/traces").split(";")
    if e.strip()
]
_header_groups = os.environ.get("OTEL_HEADERS", "").split(";")
for _i, _ep in enumerate(_endpoints):
    _headers = {}
    _group = _header_groups[_i] if _i < len(_header_groups) else ""
    for _pair in _group.split(","):
        _k, _, _v = _pair.partition("=")
        if _k.strip():
            _headers[_k.strip()] = _v.strip()
    provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=_ep, headers=_headers or None))
    )
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("obs-bench.agent")

client = OpenAI()
MODEL = "gpt-4o-mini"

LOG_PATH = HERE.parent / "results" / "experiment_log.txt"


def log(line: str):
    print(line)
    with open(LOG_PATH, "a") as f:
        f.write(line + "\n")


def weather_tool(city: str) -> str:
    """Fake local 'tool' -- no network call, deterministic, fast.
    With --seed-failure, returns truncated/malformed JSON on purpose."""
    if SEED_FAILURE:
        return '{"temp_f": 72, "cond'  # deliberately truncated mid-string
    return json.dumps({"temp_f": 72, "condition": "clear", "city": city})


def unit_convert(temp_f: float) -> float:
    return round((temp_f - 32) * 5.0 / 9.0, 1)


def run(query: str):
    run_id = f"{int(time.time())}{'_fail' if SEED_FAILURE else '_ok'}"
    log(f"\n=== RUN {run_id} === query={query!r} seed_failure={SEED_FAILURE}")
    t_run0 = time.time()

    with tracer.start_as_current_span("agent_run") as root:
        root.set_attribute("run.id", run_id)
        root.set_attribute("run.query", query)

        # --- step 1: classify -------------------------------------------------
        t0 = time.time()
        with tracer.start_as_current_span("classify") as span:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": "Classify the user's request in one word: weather, other."},
                    {"role": "user", "content": query},
                ],
                max_tokens=5,
            )
            classification = resp.choices[0].message.content.strip()
            usage = resp.usage
            span.set_attribute("llm.input_tokens", usage.prompt_tokens)
            span.set_attribute("llm.output_tokens", usage.completion_tokens)
            span.set_attribute("classification", classification)
        dt_classify = time.time() - t0
        log(f"[classify] {dt_classify*1000:.0f}ms tokens_in={usage.prompt_tokens} tokens_out={usage.completion_tokens} -> {classification}")

        # --- step 2: weather tool (local, fast) --------------------------------
        t0 = time.time()
        weather_error = None
        with tracer.start_as_current_span("weather_tool") as span:
            raw = weather_tool("Boston")
            span.set_attribute("tool.raw_output", raw)
            try:
                weather = json.loads(raw)
                span.set_attribute("tool.status", "ok")
            except json.JSONDecodeError as e:
                weather_error = str(e)
                span.set_attribute("tool.status", "error")
                span.set_attribute("tool.error", weather_error)
                span.record_exception(e)
                weather = {"temp_f": 72, "condition": "unknown (parse failed, fallback used)", "city": "Boston"}
        dt_weather = time.time() - t0
        log(f"[weather_tool] {dt_weather*1000:.1f}ms status={'ERROR: ' + weather_error if weather_error else 'ok'} raw={raw!r}")

        # --- step 3: unit convert (local, fast) --------------------------------
        t0 = time.time()
        with tracer.start_as_current_span("unit_convert") as span:
            temp_c = unit_convert(weather["temp_f"])
            span.set_attribute("input_f", weather["temp_f"])
            span.set_attribute("output_c", temp_c)
        dt_convert = time.time() - t0
        log(f"[unit_convert] {dt_convert*1000:.1f}ms {weather['temp_f']}F -> {temp_c}C")

        # --- step 4: synthesize final answer -----------------------------------
        t0 = time.time()
        with tracer.start_as_current_span("synthesize") as span:
            prompt = (
                f"The weather in {weather['city']} is {weather['condition']}, "
                f"{weather['temp_f']}F ({temp_c}C). "
                f"{'Note: the weather tool returned malformed data and a fallback value was used.' if weather_error else ''} "
                f"Answer the user's question: {query}"
            )
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=80,
            )
            answer = resp.choices[0].message.content.strip()
            usage2 = resp.usage
            span.set_attribute("llm.input_tokens", usage2.prompt_tokens)
            span.set_attribute("llm.output_tokens", usage2.completion_tokens)
        dt_synth = time.time() - t0
        log(f"[synthesize] {dt_synth*1000:.0f}ms tokens_in={usage2.prompt_tokens} tokens_out={usage2.completion_tokens}")
        log(f"[answer] {answer}")

    total = time.time() - t_run0
    total_tokens_in = usage.prompt_tokens + usage2.prompt_tokens
    total_tokens_out = usage.completion_tokens + usage2.completion_tokens
    # gpt-4o-mini pricing: $0.15 / 1M input, $0.60 / 1M output (as naturally build)
    cost = (total_tokens_in * 0.15 + total_tokens_out * 0.60) / 1_000_000

    log(f"[TOTAL] duration={total:.2f}s tokens_in={total_tokens_in} tokens_out={total_tokens_out} cost=${cost:.5f}")
    log(f"[SPAN_BREAKDOWN] classify={dt_classify*1000:.0f}ms weather_tool={dt_weather*1000:.1f}ms unit_convert={dt_convert*1000:.1f}ms synthesize={dt_synth*1000:.0f}ms")

    provider.force_flush()
    return {
        "run_id": run_id,
        "total_s": total,
        "tokens_in": total_tokens_in,
        "tokens_out": total_tokens_out,
        "cost": cost,
        "weather_error": weather_error,
    }


if __name__ == "__main__":
    result = run("What's the weather like in Boston right now, in Celsius?")
    print("\n--- RESULT ---")
    print(json.dumps(result, indent=2))
