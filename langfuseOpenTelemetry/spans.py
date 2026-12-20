import time 
from opentelemetry import trace 
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter 

provider=TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer=trace.get_tracer('obervability-demo')

def brew_coffee():
    with tracer.start_as_current_span("brew_coffee") as span:
        span.set_attribute("strength","strong")
        time.sleep(0.5)

if __name__=="__main__":
    brew_coffee()
