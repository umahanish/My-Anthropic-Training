# 03. Context engineering: the smallest set of high-signal tokens

> **Source:** [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), Anthropic Engineering, September 29, 2025.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** everything the model sees (system prompt, tools, examples, history, retrieved data) shares one limited attention budget, so the job is to keep only what raises the odds of the right result.

**Where it fits:** Module 1 introduces the term (section 10.1 of the GenAI Foundations guide) and Module 7 Lab 3.2 practises `/compact`. This card is the full picture to show in Module 4 or Module 8, before long-running agents.

## The picture

```mermaid
flowchart LR
    subgraph W["The context window: one shared attention budget"]
        SP["System prompt<br/>right altitude"]
        T["Tools<br/>few, distinct, token-efficient"]
        E["Examples<br/>a few canonical ones"]
        H["Message history"]
        D["Data loaded just in time"]
    end
    R["References kept outside<br/>file paths, queries, links"] -->|"load only when needed"| D
    H -->|"near the limit"| CO["Compaction<br/>summarise and restart"]
    H -->|"milestones"| N["Notes file<br/>written outside, read back later"]
    H -->|"big side task"| SA["Subagent<br/>clean window, returns a short summary"]
    classDef win fill:#fef3c7,stroke:#b45309,color:#111;
    class SP,T,E,H,D win;
```

## How it works

1. **Context rot.** As the window fills, the model gets worse at recalling what is in it. Every token spends some attention, so more is not better.
2. **Right altitude for prompts.** Avoid both brittle if-then rules and vague advice. Start small, then add instructions for failures you actually saw.
3. **Lean tools and examples.** Overlapping tools force the model to guess. A few varied examples teach more than a long list of edge cases.
4. **Just in time.** Keep light references (paths, queries) and let the agent load data with tools when it needs it. Claude Code does this with CLAUDE.md plus file search.
5. **Three ways to survive long tasks:** compaction for long back-and-forth, a notes file for work with clear milestones, and subagents for parallel exploration.

## Numbers worth quoting (as Anthropic reports them)

- Subagents may explore with tens of thousands of tokens and hand back a summary of about 1,000 to 2,000 tokens.
- When Claude Code compacts, it keeps the summary plus the five most recently opened files.

## The architect's takeaway

Prompt engineering asks "what should I say?". Context engineering asks "what should the model be looking at, right now, at this step?". In design reviews, ask where each block of context comes from, who decides to load it, and when it is dropped.

## Teach it in 10 minutes

1. Draw an empty box and label it 200K tokens. Ask the room what they would put in it for a support agent.
2. Fill it on the whiteboard until it overflows. Then cross things out and replace them with references.
3. Map the three long-task techniques to tasks the students know: a long chat (compaction), a multi-day migration (notes file), a research question (subagents).

## Check yourself

<details>
<summary>1. Why can a bigger context window still give worse answers?</summary>

Because recall drops as the window fills. Each extra token competes for the same attention, so low-value tokens make the important ones harder to use.
</details>

<details>
<summary>2. Your agent will run for three days on one task. Which technique do you start with?</summary>

Structured notes outside the window (a progress file), because the work has milestones and must survive restarts. Compaction alone loses detail; see card 09 for a full design.
</details>
