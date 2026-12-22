"""2.11's seeded bug: BatchSpanProcessor + os._exit() loses the span.

Runs BOTH the broken and the fixed version against the REAL Phoenix, and
prints the span count before and after each, so the loss is visible as a
number rather than asserted.
"""
import json
import os
import time
import subprocess
import sys
import urllib.request

PHX = "http://localhost:6006/v1/projects/default/spans?limit=1000"


def span_count():
    n, cur = 0, None
    while True:
        page = json.load(urllib.request.urlopen(PHX + (f"&cursor={cur}" if cur else "")))
        n += len(page["data"])
        cur = page.get("next_cursor")
        if not cur:
            return n


CHILD = '''
import os, sys
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

provider = TracerProvider(resource=Resource.create({"service.name": "flush-demo"}))
provider.add_span_processor(BatchSpanProcessor(
    OTLPSpanExporter(endpoint="http://localhost:6006/v1/traces")))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("flush.demo")

with tracer.start_as_current_span("SPAN_NAME") as s:
    ctx = s.get_span_context()
    print(f"REAL SPAN ID: {ctx.span_id:016x}")
    print(f"REAL TRACE ID: {ctx.trace_id:032x}")

if FLUSH:
    print("Calling provider.force_flush() before exit.")
    provider.force_flush()
    print("Flush complete, exiting cleanly.")
else:
    print("Simulating a crash / SIGKILL: os._exit(0), no flush, no atexit hooks.")
    os._exit(0)
'''


SETTLE = 4          # measured: Phoenix needs ~3s to ingest before the count moves


def settle(why):
    """Wait for Phoenix to ingest, counting down out loud.

    The wait is real -- Phoenix ingests asynchronously -- but a blank screen
    for 4s reads as a frozen recording. Show the countdown so the pause is
    legible as a pause.
    """
    for i in range(SETTLE, 0, -1):
        print(f"  ...{why}, {i}s to go")
        time.sleep(1)


def run(name, flush):
    src = CHILD.replace("SPAN_NAME", name).replace("FLUSH", "True" if flush else "False")
    subprocess.run([sys.executable, "-c", src], check=False)


print("-" * 62)
print("=== BEFORE: checking real span count in Phoenix")
print("-" * 62)
before = span_count()
print(f"  >>> Phoenix span count: {before} <<<")
print()
print("-" * 62)
print("=== Running broken.py  (BatchSpanProcessor, os._exit, NO flush)")
print("-" * 62)
run("broken_span", flush=False)
settle("letting Phoenix ingest")
print()
print("-" * 62)
print("=== AFTER broken run: checking Phoenix again")
print("-" * 62)
mid = span_count()
print(f"  >>> Phoenix span count: {mid} <<<   (lost: {before + 1 - mid})")
print()
print("-" * 62)
print("=== Running fixed.py  (adds provider.force_flush() before exit)")
print("-" * 62)
run("fixed_span", flush=True)
settle("letting Phoenix ingest")
print()
print("-" * 62)
print("=== AFTER fixed run: checking Phoenix again")
print("-" * 62)
after = span_count()
print(f"  >>> Phoenix span count: {after} <<<   (gained: {after - mid})")
