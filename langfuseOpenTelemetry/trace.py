import time 

from opentelemetry import trace 
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter 

provider=TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer=trace.get_tracer('obervability-demo')


def make_breakfast():
    with tracer.start_as_current_span("make_breakfast") as parent_span:
        trace_id=parent_span.get_span_context().trace_id

        with tracer.start_as_current_span('make_toast') as span:
            span.set_attribute("bread_type","wheat")
            time.sleep(0.3)

        with tracer.start_as_current_span('brew_coffee') as span:
            span.set_attribute("strength","strong")
            time.sleep(0.5)

        return trace_id


if __name__=="__main__":
    trace_id=make_breakfast()
    print(f'\n all span share trace_id:{trace_id:#x}')

