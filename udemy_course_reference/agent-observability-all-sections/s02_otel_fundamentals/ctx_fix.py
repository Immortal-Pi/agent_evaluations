"""The fix: capture the context and attach it inside the thread."""
import threading, contextvars
from opentelemetry import trace, context as otel_context
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource

provider = TracerProvider(resource=Resource.create({"service.name":"ctx-fix"}))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("ctx-fix")
out={}

def worker(label, ctx):
    token = otel_context.attach(ctx)          # carry it forward by hand
    try:
        with tracer.start_as_current_span(label) as s:
            c=s.get_span_context()
            par=s.parent.span_id if s.parent else None
            out[label]=(format(c.trace_id,'032x')[:8],
                        format(par,'016x') if par else "NO PARENT")
    finally:
        otel_context.detach(token)

with tracer.start_as_current_span("process_request") as root:
    c=root.get_span_context()
    print(f"parent process_request  trace={format(c.trace_id,'032x')[:8]} span={format(c.span_id,'016x')}")
    ctx = otel_context.get_current()
    t=threading.Thread(target=worker, args=("thread_WITH_context", ctx))
    t.start(); t.join()
for k,(tr,par) in out.items():
    print(f"  {k:22s} trace={tr}  parent={par}")
