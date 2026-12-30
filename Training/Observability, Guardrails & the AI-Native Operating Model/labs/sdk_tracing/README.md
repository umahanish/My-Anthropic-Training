# Lab D: Tracing with the Anthropic SDK and OpenTelemetry

**Time:** 20 minutes. **You need:** `pip install -r ../../requirements.txt` (the Anthropic SDK and the
OpenTelemetry SDK). No API key: a local stand-in answers the calls.

> **Topic:** 10.1 (optional extension). **Plan:** none needed; a local stand-in answers. `--live` needs a
> Claude Console API account, which Pro does not include.
>
> **Goal:** see the Anthropic SDK create OpenTelemetry spans by itself.
> **Done when:** the output shows `anthropic.messages.create` nested under `answer_question`, with the same
> trace id in the `traceparent` header.

In Lab A you wrote your own tracer to learn what a span is. In production you don't: you use
**OpenTelemetry**, the open standard that Datadog, Grafana, Honeycomb, New Relic and the rest all accept.
The Anthropic Python SDK creates a span for every API call by itself, as soon as your program registers an
OpenTelemetry `TracerProvider` **before the first call**.

```mermaid
flowchart LR
    subgraph app [Your program]
        A["answer_question<br/>(your span)"] --> S["anthropic.messages.create<br/>(the SDK's span, kind CLIENT)"]
    end
    S -- "HTTP request with header<br/>traceparent: 00-TRACEID-SPANID-01" --> API[(Claude API)]
    app -. "export (OTLP)" .-> B[("Your tracing backend")]
```

## Run it

```bash
cd labs/sdk_tracing
python trace_sdk_demo.py
```

Expected output (ids and times differ on every run):

```text
Reply: Hello from the local stand-in.

answer_question  [INTERNAL, 12.1 ms, trace 3f715521]
    app.feature = contract_lookup
    anthropic.messages.create  [CLIENT, 11.4 ms, trace 3f715521]
        gen_ai.request.model = claude-opus-5-5
        gen_ai.usage.input_tokens = 25
        gen_ai.usage.output_tokens = 7
        anthropic.request.id = req_local1
        anthropic.message.stop_reason = end_turn
        gen_ai.conversation.id = lab-conv-001

Header the API received: traceparent = 00-3f715521967426f44c7886c2cdbd210b-c5ac750592c5df9d-03
The middle part is the trace id: the same id as your spans, so a server can join the trace.
```

Then run `python trace_sdk_demo.py --content` and compare. Two new attributes appear,
`gen_ai.input.messages` and `gen_ai.output.messages`, with the prompt and the reply in them.

## What to notice

1. **Nesting is free.** The SDK's span is a child of `answer_question` because it was the current span. You
   did not pass anything.
2. **Metadata only by default.** Tokens, model, stop reason and request id are recorded. The prompt is not,
   until you choose `content_mode: "content"` (or set `ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE=content`).
   Same idea as `redact()` in Lab A and `OTEL_LOG_USER_PROMPTS` in Claude Code.
3. **Keep the request id.** `anthropic.request.id` is what Anthropic support asks for when you report a problem
   with one call.
4. **One conversation, one id.** `client.with_options(open_telemetry={**client.open_telemetry,
   "conversation_id": ...})` tags every call of a conversation so you can find them together.
5. **Token counts differ slightly.** On the span, `gen_ai.usage.input_tokens` includes cached tokens. In the
   API response, `usage.input_tokens` does not. Say which one a dashboard uses.
6. **Turn it off** with `Anthropic(open_telemetry=False)` if a team sends traces elsewhere.

> **Checkpoint D.** Your security team says prompts must never leave the company network, but they want
> latency and cost per call. Which settings do you choose, and which attribute would you add to your own span
> so they can split cost by feature? (Answer: default metadata-only mode, export only to the internal
> collector, and an attribute such as `app.feature`, as the demo does.)

## Going live

`python trace_sdk_demo.py --live` sends the same request to real Claude Opus 5.5 (`ant auth login` or
`ANTHROPIC_API_KEY`). It uses server-side fallbacks, so if Claude declines the request it is retried on another
model. To send spans to a real backend, replace the in-memory exporter with
`opentelemetry-exporter-otlp` and your collector's address. Anthropic can also send server-side traces of your
API traffic to a destination your admin sets up in the Claude Console; that is an admin decision, not part of
this lab.

Tested with `anthropic` 2.20.0 and `opentelemetry-sdk` 1.46.1.
