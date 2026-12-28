# Observability and Guardrails Cheat Sheet

## The loop

```mermaid
flowchart LR
    O["Observe<br/>traces, metrics, events"] --> G["Guard<br/>input, tool, output"]
    G --> E["Evaluate<br/>cases, pass@k, gate"]
    E --> I["Improve<br/>fix, new case"]
    I --> O
```

## Which signal answers which question

| Question | Signal | Example |
|---|---|---|
| What did this one request do, and where did the time go? | **Trace** (spans) | `interaction` → `llm` → `tool` → `guard.output` |
| How many, how fast, how much, over time? | **Metric** | tokens, cost, p95 latency, sessions |
| What happened at one moment, with details? | **Event** (log) | a tool decision, a blocked prompt |

## Claude Code telemetry

```bash
export CLAUDE_CODE_ENABLE_TELEMETRY=1
export OTEL_METRICS_EXPORTER=console OTEL_LOGS_EXPORTER=console   # or otlp
export OTEL_METRIC_EXPORT_INTERVAL=5000 OTEL_LOGS_EXPORT_INTERVAL=5000   # ms, for demos
export CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1 OTEL_TRACES_EXPORTER=console # traces (beta)
```

| Variable | Turns on | Default |
|---|---|---|
| `OTEL_LOG_USER_PROMPTS=1` | Prompt text in events | off (redacted) |
| `OTEL_LOG_TOOL_DETAILS=1` | Tool parameters | off |
| `OTEL_LOG_TOOL_CONTENT=1` | Tool input and output in spans (needs tracing) | off |

Span tree: `interaction` → `llm_request`, `tool` → `tool.blocked_on_user`, `tool.execution`.
Join a hook's log to `claude_code.tool_decision` events by `tool_use_id`.

## PreToolUse hook answer

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse",
  "permissionDecision": "ask",
  "permissionDecisionReason": "Force push needs a person to confirm"}}
```

`deny` beats `defer` beats `ask` beats `allow`. In auto mode a hook's `ask` still sends the call to the
permission prompt instead of letting the classifier decide.

## The three controls in Claude Code

| | Rules | Hook | Sandbox |
|---|---|---|---|
| Covers | every tool | every tool you match | Bash, PowerShell, Monitor and their children |
| Decides by | pattern | your code | the operating system |
| Can ask a person | yes | yes (`ask`) | via the retry, in manual mode only |
| Misses | anything you didn't list | anything you didn't code | Read, Edit, Write, hooks, local MCP servers |

"Bash sandboxing isn't a security boundary." Strict sandbox mode: `sandbox.allowUnsandboxedCommands: false`.

## Guards in an app

| Layer | Checks | Catches |
|---|---|---|
| Input | length, normalised text (NFKC), decoded Base64, hidden HTML comments | injected instructions |
| Tool | allowlist, argument types, **approval for side effects** | harm the model was talked into |
| Output | secrets in any form (spaced, reversed, encoded), personal data | what the other layers missed |

**ASR** = attacks that did harm / attacks. **FPR** = normal questions blocked / normal questions. Report both.
Test monitors the same way: plant known attacks and count how many get through (METR, Dec 2026: 861 planted,
15% blocked, none flagged by humans).

**Redact error text too.** A failed `git` call can print `https://user:TOKEN@host` (`mcp-server-git` before
2026.12.25). Local MCP servers: localhost only, with authentication. Pin packages and check advisories
(`pymilvus` 3.0.6 stole credentials on import; check with `pip show`, never by importing).

## Evals

| Term | Meaning |
|---|---|
| Regression case | Passed before; must keep passing. Gate on it. |
| Capability case | Something you are still improving. Track it. |
| pass@k | At least one of k tries passes. "Can it?" |
| pass^k | All k tries pass. "Will it, every time?" |
| Twin | For every "must refuse", a "must answer" that looks similar. |

Start with 20 to 50 cases taken from real failures. Grade the outcome, not the path.
A new model is a change: run the gate before you switch (Opus 5.6 and Sonnet 5.6, 21 Dec 2026, same prices,
thinking always on, structured outputs can fail the schema: `stop_reason: "schema_enforcement_failed"`).

## Anthropic SDK tracing (Python)

```python
from anthropic import Anthropic
client = Anthropic()                                            # spans on, metadata only
client = Anthropic(open_telemetry={"traces": {"content_mode": "content"}})  # adds messages
tagged = client.with_options(open_telemetry={**client.open_telemetry, "conversation_id": "c-42"})
```

Each call is an `anthropic.messages.create` span with model, token counts, request id and stop reason,
nested under your current span. The `traceparent` header is sent with the request.
