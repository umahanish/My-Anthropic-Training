# 14. How Claude Code auto mode decides: a two-stage classifier

> **Source:** [How we built Claude Code auto mode: a safer way to skip permissions](https://www.anthropic.com/research/claude-code-auto-mode), Anthropic Engineering, March 25, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** instead of asking the user about every action, auto mode lets safe actions through by rule and sends the rest to a fast filter, then to a careful reviewer only when the filter flags something.

**Where it fits:** Module 7 teaches what auto mode is and how to leave it; Module 10's trainer guide compares a hook's `ask` with the classifier. This card shows how the classifier itself is built.

## The picture

```mermaid
flowchart TD
    A["Agent proposes an action"] --> T{"Tier"}
    T -->|"read-only tool"| OK["Run"]
    T -->|"edit inside the project"| OK
    T -->|"anything else"| C1["Stage 1: fast yes/no filter<br/>leans towards blocking"]
    C1 -->|"clearly fine"| OK
    C1 -->|"flagged"| C2["Stage 2: step-by-step review"]
    C2 -->|"fine"| OK
    C2 -->|"block"| D["Denied with a reason<br/>agent tries a safer route"]
    D -->|"3 in a row or 20 in total"| H["Ask the human"]
    PI["Probe on tool outputs<br/>screens for prompt injection"] -.-> A
    classDef stop fill:#fee2e2,stroke:#b91c1c,color:#111;
    classDef go fill:#dcfce7,stroke:#15803d,color:#111;
    class D,H stop;
    class OK go;
```

## How it works

1. **The problem:** users approved 93% of permission prompts, so many stopped reading them.
2. **Tiers first.** Read-only tools and in-project edits skip the classifier; broad "allow all code execution" rules are dropped when auto mode starts.
3. **Two stages.** A cheap single-token filter handles most actions. Only flagged ones get the slower reasoning review, which cuts false alarms.
4. **The classifier does not see the agent's prose or tool outputs**, only the user's messages and the proposed tool calls, so the agent cannot argue its way past it and injected text has less pull.
5. **Deny and continue.** A blocked action goes back to the agent with a reason. Repeated denials hand control back to a person.

## Numbers worth quoting (as Anthropic reports them)

- On 10,000 real internal actions, stage 1 alone wrongly blocked 8.5%; the full pipeline wrongly blocked 0.4%.
- On 52 real "overeager" actions, the full pipeline still let 17% through. Anthropic calls this the honest number.

## The architect's takeaway

A model-based guard reduces risk; it does not remove it. A 17% miss rate is why auto mode sits on top of sandboxing (card 13) and environment containment (card 15), not instead of them.

## Teach it in 10 minutes

1. Ask who has clicked "approve" without reading. That is the 93%.
2. Draw the tiers, then the two stages. Ask why stage 1 should lean towards blocking.
3. Show the 17% and ask: "What catches the rest?" Lead into card 15.

## Check yourself

<details>
<summary>1. Why hide the agent's own explanation from the classifier?</summary>

So a persuasive or injected explanation cannot talk the classifier into approving an action. It judges what the agent will do, not what it says.
</details>

<details>
<summary>2. Why two stages instead of one careful reviewer?</summary>

Cost and speed. Most actions are obviously fine, so a cheap filter clears them and the expensive review runs only on the few that look risky.
</details>
