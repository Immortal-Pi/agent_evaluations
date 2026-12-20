import os 
import base64
import time 

from dotenv import load_dotenv

load_dotenv()

auth=base64.b64encode(
    f'{os.environ['LANGFUSE_PUBLIC_KEY']}:{os.environ['LANGFUSE_SECRET_KEY']}'.encode()

).decode()
os.environ['OTEL_EXPORTER_OTLP_ENDPOINT']=f'{os.environ['LANGFUSE_HOST']}/api/public/otel'
os.environ['OTEL_EXPORTER_OTLP_HEADERS']=f'Authorization=Basic {auth}'

from opentelemetry import trace 
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    BatchSpanProcessor,
    ConsoleSpanExporter
)
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

provider=TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter())) # local console 
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))  # langfuse 
trace.set_tracer_provider(provider)
tracer=trace.get_tracer('obervability-demo')

def make_breakfast():
    with tracer.start_as_current_span('make_breakfast') as parent_span:
        with tracer.start_as_current_span('make_toast') as span:
            span.set_attribute('bread_type','wheat')
            time.sleep(0.3)

        with tracer.start_as_current_span('brew_coffee') as span:
            span.set_attribute('strength','strong')
            time.sleep(0.5)

        return parent_span.get_span_context().trace_id

if __name__=='__main__':
    trace_id=make_breakfast()
    print(f'\n trace_id:{trace_id:#x}')
    provider.force_flush()
    print('Flused to Langfuse')