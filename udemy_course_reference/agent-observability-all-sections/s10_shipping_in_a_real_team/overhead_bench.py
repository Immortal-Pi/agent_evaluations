"""10.1: what does tracing cost the hot path? MEASURED on this machine, not simulated.
 A: BatchSpanProcessor with an in-process exporter (no network).
 B: SimpleSpanProcessor with an exporter that takes 2 ms per export (a modest network round trip).
 C: a dead collector: the hot path with BatchSpanProcessor, then how long force_flush() blocks at shutdown.
Your numbers will differ with your CPU; the RATIOS are the lesson."""
import time
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor, SpanExporter, SpanExportResult
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter


class Sink(SpanExporter):
    def __init__(self, delay=0.0): self.delay = delay; self.n = 0
    def export(self, spans):
        time.sleep(self.delay); self.n += len(spans); return SpanExportResult.SUCCESS
    def shutdown(self): pass


def per_span_us(proc, n):
    prov = TracerProvider(); prov.add_span_processor(proc); tr = prov.get_tracer("bench")
    t = time.perf_counter()
    for i in range(n):
        with tr.start_as_current_span("work") as s: s.set_attribute("i", i)
    dt = time.perf_counter() - t
    return dt / n * 1e6, prov


N = 3000
a, prov = per_span_us(BatchSpanProcessor(Sink(), max_queue_size=N + 10, max_export_batch_size=512), N); prov.shutdown()
b, prov = per_span_us(SimpleSpanProcessor(Sink(0.002)), 300); prov.shutdown()
print(f"A BatchSpanProcessor        {a:9.1f} us/span")
print(f"B SimpleSpanProcessor+2ms   {b:9.1f} us/span   ({b / a:,.0f}x the batch processor)")
dead = OTLPSpanExporter(endpoint="http://127.0.0.1:9/v1/traces", timeout=2)
c, prov = per_span_us(BatchSpanProcessor(dead, max_queue_size=N + 10), 500)
t = time.perf_counter(); prov.force_flush(timeout_millis=30000); fl = time.perf_counter() - t
print(f"C dead collector, hot path  {c:9.1f} us/span   (unaffected)")
print(f"  force_flush() blocked     {fl:9.2f} s        (this is the shutdown cost of a dead collector)")
try: prov.shutdown()
except Exception: pass
