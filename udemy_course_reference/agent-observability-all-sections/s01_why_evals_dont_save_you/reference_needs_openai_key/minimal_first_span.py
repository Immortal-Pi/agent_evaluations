#!/usr/bin/env python3
"""The minimal traced function shown in lecture 1.4. One function, one span,
one real OpenAI call, exported to the real local Phoenix instance."""
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

provider = TracerProvider(resource=Resource.create({"service.name": "first-span-demo"}))
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint="http://localhost:6006/v1/traces")))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("first-span-demo")

client = OpenAI()


def ask_the_model(question: str) -> str:
    with tracer.start_as_current_span("ask_the_model") as span:
        span.set_attribute("question", question)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": question}],
            max_tokens=20,
        )
        answer = resp.choices[0].message.content.strip()
        span.set_attribute("answer", answer)
        span.set_attribute("tokens_in", resp.usage.prompt_tokens)
        span.set_attribute("tokens_out", resp.usage.completion_tokens)
        return answer


if __name__ == "__main__":
    result = ask_the_model("Name one benefit of distributed tracing, in five words or fewer.")
    print("ANSWER:", result)
    provider.force_flush()
