# 02. Multi-agent research: a lead agent and parallel subagents

> **Source:** [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system), Anthropic Engineering, June 13, 2025.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** for open-ended research, one lead agent plans and spends a large token budget across several subagents that search in parallel, each in its own clean context.

**Where it fits:** Module 8, right after Lab 5 (orchestrator-workers). The course already teaches the pattern; this card adds what Anthropic learned running it in production.

## The picture

```mermaid
flowchart TD
    U["User question"] --> L["Lead agent<br/>plans, saves the plan to memory"]
    L -->|"task + output format + limits"| S1["Subagent 1<br/>own context window"]
    L -->|"task + output format + limits"| S2["Subagent 2<br/>own context window"]
    L -->|"task + output format + limits"| S3["Subagent 3<br/>own context window"]
    S1 -->|"condensed findings"| L
    S2 -->|"condensed findings"| L
    S3 -->|"condensed findings"| L
    L -->|"need more?"| L
    L --> C["Citation agent<br/>ties each claim to a source"]
    C --> A["Answer with citations"]
    classDef lead fill:#fde2cc,stroke:#c2410c,color:#111;
    classDef sub fill:#dbeafe,stroke:#1d4ed8,color:#111;
    class L lead;
    class S1,S2,S3 sub;
```

## How it works

1. The lead agent reads the question, decides how much effort it deserves, and writes its plan to memory so a long run cannot lose it.
2. It hands each subagent a clear brief: the objective, the format to return, which tools to use and where to stop.
3. Subagents search and judge results on their own, in separate context windows, then return a short summary instead of everything they read.
4. The lead decides whether to send another round or stop.
5. A separate citation step attaches sources to the claims before the answer goes out.

## Numbers worth quoting (as Anthropic reports them)

- A lead on Claude Opus 4 with Claude Sonnet 4 subagents scored 90.2% higher than a single Opus 4 agent on Anthropic's internal research eval.
- Token usage alone explained about 80% of the score differences on BrowseComp.
- Multi-agent runs used roughly 15 times the tokens of a chat, so they only pay off on high-value questions.
- Running 3 to 5 subagents at once, each calling tools in parallel, cut research time by up to 90% on complex questions.

## The architect's takeaway

Multi-agent is a way to spend more tokens in parallel without overflowing one context window. It is not free intelligence. Use it when the task splits into independent searches and the answer is worth the bill. For tightly coupled work, such as most coding, a single agent is usually better.

## Teach it in 10 minutes

1. Draw only the user and the lead agent. Ask: "The lead has 200K tokens. How does it read 300 web pages?"
2. Add the three subagents. Point out that each one throws away most of what it read and returns a summary.
3. Add the citation agent last and ask why it is a separate step.
4. Close with the cost line: 15 times a chat. Ask the room for one task in their company where that is worth it, and one where it is not.

## Check yourself

<details>
<summary>1. Why do the subagents return a summary instead of the pages they read?</summary>

To keep the lead agent's context small and high-signal. Each subagent works as a filter, so the lead sees conclusions, not raw search results.
</details>

<details>
<summary>2. Name a task where this design is a poor fit.</summary>

A task where every step depends on the previous one, such as editing one tightly coupled code file. Parallel subagents add cost and coordination without speed.
</details>
