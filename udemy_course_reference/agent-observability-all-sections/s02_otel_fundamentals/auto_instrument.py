"""2.5 / 2.6: auto-instrumentation hooks the OpenAI client without touching your code.
This only INSTALLS the hook and prints it. It makes no API call and needs no key."""
from opentelemetry.sdk.trace import TracerProvider
from openinference.instrumentation.openai import OpenAIInstrumentor
from opentelemetry.instrumentation.openai import OpenAIInstrumentor as LLMetry

provider = TracerProvider()
OpenAIInstrumentor().instrument(tracer_provider=provider)
print("OpenInference instrumented:", OpenAIInstrumentor().is_instrumented_by_opentelemetry)
OpenAIInstrumentor().uninstrument()
LLMetry().instrument(tracer_provider=provider)
print("OpenLLMetry instrumented:  ", LLMetry().is_instrumented_by_opentelemetry)
