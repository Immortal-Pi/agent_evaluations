"""Does context survive a raw thread? Run it and read the parent ids."""
import asyncio, threading
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource

provider = TracerProvider(resource=Resource.create({"service.name":"ctx-test"}))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("ctx-test")

def ids(span):
    c = span.get_span_context()
    return format(c.trace_id,'032x')[:8], format(c.span_id,'016x')

results = {}

def in_thread(label):
    with tracer.start_as_current_span(label) as s:
        c = s.get_span_context()
        par = s.parent.span_id if s.parent else None
        results[label] = (format(c.trace_id,'032x')[:8],
                          format(par,'016x') if par else "NO PARENT")

async def in_task(label):
    with tracer.start_as_current_span(label) as s:
        await asyncio.sleep(0.01)
        c = s.get_span_context()
        par = s.parent.span_id if s.parent else None
        results[label] = (format(c.trace_id,'032x')[:8],
                          format(par,'016x') if par else "NO PARENT")

async def main():
    with tracer.start_as_current_span("process_request") as root:
        rt, rs = ids(root)
        print(f"parent process_request  trace={rt} span={rs}")
        # 1. asyncio tasks
        await asyncio.gather(in_task("fetch_users"), in_task("fetch_orders"))
        # 2. a raw thread, no context carried
        t = threading.Thread(target=in_thread, args=("thread_no_context",))
        t.start(); t.join()
    for k,(tr,par) in results.items():
        print(f"  {k:22s} trace={tr}  parent={par}")

asyncio.run(main())
