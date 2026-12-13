"""See the spans the Anthropic Python SDK creates by itself, nested inside your own span.

    pip install -r ../../requirements.txt
    python trace_sdk_demo.py                 # local stand-in API: no key, no network
    python trace_sdk_demo.py --content       # also record prompts and replies on the span (opt-in)
    python trace_sdk_demo.py --live          # real Claude (needs `ant auth login` or ANTHROPIC_API_KEY)

The SDK makes one span per API call when an OpenTelemetry TracerProvider is registered before the first
call. By default the span holds metadata only (model, tokens, request id), never the prompt.
"""
from __future__ import annotations

import argparse
import os
import sys

try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
    from anthropic import Anthropic
except ImportError as missing:
    sys.exit(f"Missing package: {missing.name}. Run: pip install -r ../../requirements.txt")

import fake_messages_api

SHOW = ("gen_ai.request.model", "gen_ai.usage.input_tokens", "gen_ai.usage.output_tokens",
        "anthropic.request.id", "anthropic.message.stop_reason", "gen_ai.conversation.id",
        "gen_ai.input.messages", "gen_ai.output.messages")


def setup_tracing() -> InMemorySpanExporter:
    """Register a TracerProvider BEFORE the first API call. In production you would add an OTLP exporter."""
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    return exporter


def shown_attributes(span) -> list[tuple[str, str]]:
    """The attributes worth printing: the SHOW list, then anything your own code added under app."""
    picked = [(key, str(span.attributes[key])) for key in SHOW if key in span.attributes]
    picked += [(key, str(value)) for key, value in span.attributes.items() if key.startswith("app.")]
    return picked


def print_span(span, depth: int) -> None:
    pad = "    " * depth
    ms = (span.end_time - span.start_time) / 1e6
    print(f"{pad}{span.name}  [{span.kind.name}, {ms:.1f} ms, trace {format(span.context.trace_id, '032x')[:8]}]")
    for key, value in shown_attributes(span):
        print(f"{pad}    {key} = {value[:90]}{'...' if len(value) > 90 else ''}")


def print_tree(spans) -> None:
    by_parent: dict = {}
    for s in spans:
        by_parent.setdefault(s.parent.span_id if s.parent else None, []).append(s)

    def walk(parent, depth):
        for s in sorted(by_parent.get(parent, []), key=lambda x: x.start_time):
            print_span(s, depth)
            walk(s.context.span_id, depth + 1)

    walk(None, 0)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--content", action="store_true", help="record prompts and replies on spans")
    args = ap.parse_args()

    exporter = setup_tracing()
    otel = {"traces": {"content_mode": "content"}} if args.content else {}
    if args.live:
        client = Anthropic(open_telemetry=otel) if otel else Anthropic()
    else:
        os.environ["NO_PROXY"] = ",".join(filter(None, [os.environ.get("NO_PROXY"), "127.0.0.1", "localhost"]))
        client = Anthropic(api_key="local-stand-in", base_url=fake_messages_api.start(),
                           **({"open_telemetry": otel} if otel else {}))
    # Tag every span from this conversation, so you can find all of its calls later.
    client = client.with_options(open_telemetry={**client.open_telemetry, "conversation_id": "lab-conv-001"})

    tracer = trace.get_tracer("contract-helper")
    with tracer.start_as_current_span("answer_question", attributes={"app.feature": "contract_lookup"}):
        if args.live:
            resp = client.beta.messages.create(
                model="claude-opus-5-5", max_tokens=1000, output_config={"effort": "low"},
                messages=[{"role": "user", "content": "In one sentence: what is a notice period in a contract?"}],
                betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            )
        else:
            resp = client.messages.create(
                model="claude-opus-5-5", max_tokens=1000,
                messages=[{"role": "user", "content": "In one sentence: what is a notice period in a contract?"}],
            )
    print("Reply:", "".join(getattr(b, "text", "") for b in resp.content), "\n")
    print_tree(exporter.get_finished_spans())
    if fake_messages_api.RECEIVED:
        print("\nHeader the API received: traceparent =", fake_messages_api.RECEIVED[-1]["headers"].get("traceparent"))
        print("The middle part is the trace id: the same id as your spans, so a server can join the trace.")
    if args.live:
        print("\nLive mode used server-side fallbacks: a declined request would be retried on another model.")


if __name__ == "__main__":
    main()
