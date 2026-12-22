import time

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

provider = TracerProvider(resource=Resource.create({"service.name": "manual-demo"}))
provider.add_span_processor(BatchSpanProcessor(
    OTLPSpanExporter(endpoint="http://localhost:6006/v1/traces")))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("manual.instrumentation")


def total_price(items):
    with tracer.start_as_current_span("total_price") as span:
        span.set_attribute("item_count", len(items))
        time.sleep(0.05)               # stand-in for real work
        result = sum(items)
        span.set_attribute("result", result)
        return result


items = [12, 18, 24, 15, 21, 18]
print("result =", total_price(items))
provider.force_flush()
print("span exported over OTLP/HTTP to Phoenix at localhost:6006/v1/traces")
