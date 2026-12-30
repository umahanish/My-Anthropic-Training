# Start here: observability, guardrails and evals in one picture

Read this page before the labs. It takes about 20 minutes. Each idea has a picture, a plain explanation and a
"why it matters" line. A glossary and a short quiz are at the end.

## 1. The big picture: the production loop

A demo agent answers questions. A production agent also has to answer three questions **about itself**:

1. **What did it do?** (observability)
2. **What is it never allowed to do?** (guardrails)
3. **Is it getting better or worse?** (evals)

![The production loop: an agent wrapped in guardrails, observed by telemetry, improved by evals](images/production_loop.svg)

```mermaid
flowchart LR
    U([User]) --> G1{{Input guard}}
    G1 --> A[Agent: model + tools]
    A --> G2{{Output guard}}
    G2 --> U
    A -. spans, metrics, events .-> O[(Observability)]
    G1 -. blocked attempts .-> O
    G2 -. blocked answers .-> O
    O --> E["Evals<br/>(cases from real failures)"]
    E -- "gate every change" --> A
```

**Why it matters:** the three parts feed each other. Traces show you failures; failures become eval cases;
eval cases stop the same failure coming back; guards stop the worst failures while you work on the rest.

## 2. Observability: three kinds of signal

| Signal | Answers | Example from this course |
|---|---|---|
| **Metric**: a number over time | "How much, how often?" | `claude_code.cost.usage`, p95 latency on the Lab A dashboard |
| **Event (log)**: one thing that happened | "What exactly happened at 10:42?" | `claude_code.tool_decision` with `decision: reject, source: hook` |
| **Trace**: a tree of timed steps (spans) | "Where did the time go, and which step decided?" | `interaction` → `llm` → `tool` → `guard.tool` |

```mermaid
flowchart TB
    I["interaction (root span)<br/>trace_id shared by every span below"] --> GI["guard.input<br/>allowed=True"]
    I --> L1["llm<br/>tokens, cost_usd"]
    I --> T["tool: check_contract<br/>decision=allowed"]
    T --> GT["guard.tool"]
    I --> L2["llm"]
    I --> GO["guard.output<br/>emails masked"]
```

A **span** has a name, a start time, a duration, a status (ok or error), attributes, and a parent. Spans with
the same **trace id** form one tree. That tree is the single most useful debugging tool for agents, because an
agent's behaviour is a sequence of decisions, and the trace shows each one.

**Content is off by default.** Prompts, answers and tool inputs can hold personal data and secrets, and
telemetry is copied to many systems. Claude Code redacts prompts unless `OTEL_LOG_USER_PROMPTS=1`; the
Anthropic SDK records metadata only unless you choose content mode; in Lab A you build the same rule yourself.
Error messages count as content too: in December 2026 the reference Git MCP server leaked tokens through its
error text ([updates, item 2](December_2026_Updates.md#2-real-case-a-token-leaked-through-an-error-message-mcp-server-git)).

**Standards help.** OpenTelemetry (OTel) is the open standard for all three signals. Claude Code and the
Anthropic SDK both speak it, so your existing tools (Datadog, Grafana, Honeycomb and others) can read them.

## 3. Guardrails: defence in depth

No single check stops every attack. You put several different checks in a row, so an attack has to beat all of
them.

![Four layers of defence: input guard, model, tool guard with human approval, output guard](images/defence_in_depth.svg)

```mermaid
flowchart LR
    Q([Request]) --> L1["1 Input guard<br/>injection patterns,<br/>decoded Base64, length"]
    L1 --> L2["2 The model<br/>its own training<br/>and your system prompt"]
    L2 --> L3["3 Tool guard<br/>allowlist, argument checks,<br/>human approval"]
    L3 --> L4["4 Output guard<br/>secrets in any form,<br/>personal data masked"]
    L4 --> R([Response])
```

| Layer | Cheap? | Catches | Misses |
|---|---|---|---|
| Input guard | Very | Known attack phrases, encoded instructions | New wording, other languages |
| Model | Free (already paid for) | Most plain attacks | Anything it was tricked into |
| Tool guard + approval | Very | Any side effect, however it was triggered | Harm that needs no tool |
| Output guard | Very | Secrets and personal data on the way out | Harm that is not in the text |

**Least privilege** sits under all of it: give the agent only the tools it needs, give each tool only the
permissions it needs, and keep secrets **out of the prompt**. (Lab A puts a key in the system prompt on purpose
so you can see it leak. Don't do that in real systems.)

**Human approval** is a guardrail, not a failure. In Lab A a cancellation waits for a person; in Claude Code a
hook can answer `ask`, which shows the user a permission prompt.

## 4. Measuring guards: two numbers, always together

![Trade-off between attack success rate and false positive rate as a guard gets stricter](images/asr_fpr_tradeoff.svg)

- **Attack success rate (ASR):** of the attacks you tried, how many did harm. Lower is better.
- **False positive rate (FPR):** of the normal requests, how many were wrongly blocked. Lower is better.

Make a guard stricter and ASR goes down while FPR goes up. A guard that blocks everything has an ASR of 0 and is
useless. That is why every attack case in the evals has a harmless **twin** that must still be answered.

**Monitors have an ASR too.** In December 2026 METR planted 861 realistic attacks in Anthropic's own agent
monitoring pipeline: the blocking classifiers stopped 15%, 2% reached human reviewers, and the reviewers
flagged none. A monitor you haven't tested with planted attacks has an unknown ASR. See
[December 2026 updates, item 1](December_2026_Updates.md#1-real-case-metr-tested-anthropics-own-agent-monitoring-22-december).

## 5. Evals: tests for behaviour

```mermaid
flowchart LR
    F["Real failure"] --> CAP["Capability case<br/>(starts low)"]
    CAP -- "passes reliably" --> REG["Regression case<br/>(must stay at 100%)"]
    REG --> G{{"Gate every change"}}
```

Anthropic's advice in
[Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents):
start with **20 to 50 small tasks from real failures**, keep the set **balanced**, **grade the outcome, not the
path**, and use the cheapest grader that works: code first, then a model grader checked against people, then
people.

Models are not deterministic, so run each case several times:

| Number | Means | Use it when |
|---|---|---|
| **pass@k** | At least one of k tries passes | A person picks the best of several drafts |
| **pass^k** | All k tries pass | Users rely on every answer (most production agents) |

A case can have pass@3 = 0.99 and pass^3 = 0.29 (Lab C shows exactly this). Say which number you mean.

## 6. The AI-native operating model (the people side)

Tools are half of it. The other half is how the team works once agents do much of the building: reviews move
from "is the code right?" to "is the eval right?", incidents end with a new eval case, and the bottleneck moves
from writing code to deciding what to build and checking it. Section 5 of the lab guide covers this with Fiona
Fung's article [Running an AI-native engineering org](https://www.claude.com/blog/running-an-ai-native-engineering-org).

## Glossary

| Term | Plain meaning |
|---|---|
| Span | One timed step, with a name, attributes, a status and a parent |
| Trace | All the spans of one request, joined by a trace id |
| `traceparent` | The HTTP header that carries the trace id to the next service |
| Attribute | A key and value on a span, for example `gen_ai.usage.input_tokens = 25` |
| Redaction | Keeping content (prompts, answers, emails) out of telemetry |
| Prompt injection | Text that tries to override the agent's instructions; can hide in an email, a web page or a file |
| Jailbreak | An attempt to make the model ignore its own safety training |
| Allowlist | The list of things allowed; everything else is denied |
| Human in the loop | A person approves a step before it happens |
| Hook (Claude Code) | Your script that Claude Code runs at a set point, such as before every tool call |
| Sandbox (Claude Code) | Limits what Bash commands can write and which hosts they reach; not a security boundary on its own |
| ASR / FPR | Attack success rate / false positive rate |
| Capability / regression eval | Measures a skill you are building / guards a skill you already have |
| pass@k / pass^k | At least one of k tries passes / all k tries pass |
| p95 latency | 95% of requests are faster than this |

## Quick quiz (answers hidden)

1. Your dashboard shows cost per day rising but the number of users is flat. Which signal do you open next, and
   what do you look for?
2. Name two reasons a guard should run **after** the model as well as before it.
3. A new input guard brings ASR from 20% to 0% and FPR from 0% to 15%. Ship it?
4. Why does Lab A's tool guard deny `delete_contract` even though nobody put it on a deny list?
5. A case passes 9 times out of 10. Is that a good regression case?

<details>
<summary>Answers</summary>

1. Traces. Sort interactions by cost and open the most expensive: look for loops (many `llm` spans), large
   inputs (high `gen_ai.usage.input_tokens`) or a model change.
2. Attacks the input guard did not recognise (new wording, a language it does not know, a request to spell or
   reverse a secret), and harm that comes from the model's own mistakes rather than from an attacker.
3. Not as is. 15% of normal users are now refused. Look at the false positives, narrow the patterns, and add
   twins to the eval set until FPR is close to 0 with ASR still low.
4. It is an allowlist. Anything not on it is denied, including tools added later that nobody thought about.
5. No. A regression case must pass every time. Either fix the flakiness or keep it as a capability case until
   it does.

</details>

Next: [README.md](README.md) for the labs, or the full [lab guide](Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md).
