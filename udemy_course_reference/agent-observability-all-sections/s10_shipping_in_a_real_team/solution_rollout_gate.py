import time
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor, SpanExporter, SpanExportResult


class Sink(SpanExporter):
    def __init__(self, d=0.0): self.d = d
    def export(self, s): time.sleep(self.d); return SpanExportResult.SUCCESS
    def shutdown(self): pass


def overhead_us(proc, n):
    prov = TracerProvider(); prov.add_span_processor(proc); tr = prov.get_tracer("g"); t = time.perf_counter()
    for _ in range(n):
        with tr.start_as_current_span("w"): pass
    d = (time.perf_counter() - t) / n * 1e6; prov.shutdown(); return d


def ok_to_roll_out(us_per_span, spans_per_run=8, run_seconds=3.5):
    return us_per_span * 1e-6 * spans_per_run / run_seconds < 0.001


a = overhead_us(BatchSpanProcessor(Sink(), max_queue_size=3100), 3000)
b = overhead_us(SimpleSpanProcessor(Sink(0.002)), 200)
print(f"A batch  {a:8.1f} us/span -> ok_to_roll_out = {ok_to_roll_out(a)}")
print(f"B simple {b:8.1f} us/span -> ok_to_roll_out = {ok_to_roll_out(b)}")
