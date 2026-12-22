from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

resource = Resource.create({"service.name": "exporter-demo-http"})
provider = TracerProvider(resource=resource)
exporter = OTLPSpanExporter(endpoint="http://localhost:6006/v1/traces")
provider.add_span_processor(BatchSpanProcessor(exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("exporter.demo")

with tracer.start_as_current_span("http_export_span") as span:
    span.set_attribute("exporter.protocol", "http/protobuf")
    span.set_attribute("exporter.endpoint", "http://localhost:6006/v1/traces")
    print(f"HTTP span_id={span.get_span_context().span_id:016x} "
          f"trace_id={span.get_span_context().trace_id:032x}")

provider.shutdown()
print("HTTP exporter: shutdown complete, spans flushed")
