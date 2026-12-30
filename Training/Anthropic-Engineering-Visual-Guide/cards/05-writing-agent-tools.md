# 05. Writing tools for agents, with agents

> **Source:** [Writing effective tools for agents — with agents](https://www.anthropic.com/research/writing-tools-for-agents), Anthropic Engineering, September 11, 2025.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** a tool is a contract with a non-deterministic caller, so design it for how an agent reads it, then measure it with evals and let an agent help you improve it.

**Where it fits:** Module 6. The [MCP cheat sheet](../../MCP/MCP_Cheat_Sheet.md) already has a "Good tool design" section and the capstone rubric scores tool design. This card adds the improvement loop and the design rules behind it.

## The picture

```mermaid
flowchart LR
    P["1. Prototype the tool<br/>local MCP server"] --> EV["2. Run an eval<br/>realistic multi-step tasks"]
    EV --> TR["3. Collect transcripts<br/>tool calls, tokens, errors"]
    TR --> AG["4. Agent reads transcripts<br/>and proposes tool changes"]
    AG --> HO["5. Check on held-out tasks"]
    HO -->|"better"| P
    subgraph Rules["Design rules the loop keeps finding"]
        R1["Fewer, task-shaped tools<br/>schedule_event, not list + create"]
        R2["Namespaced names<br/>service_resource_action"]
        R3["Readable output<br/>names, not cryptic IDs"]
        R4["Concise or detailed mode"]
        R5["Errors that say how to retry"]
    end
    AG -.-> Rules
```

## How it works

1. Build a quick version and try it by hand.
2. Write eval tasks that look like real work and can take many tool calls. Grade the outcome, not the exact wording.
3. Run every task in a simple agent loop and record runtime, number of tool calls, tokens and errors.
4. Give the transcripts to a coding agent and ask it to find where the tools confused the model, then refactor them.
5. Keep a held-out set of tasks so you do not overfit the tools to the ones you looked at.

## Numbers worth quoting (as Anthropic reports them)

- Careful edits to tool descriptions helped Claude Sonnet 3.5 reach the top score on SWE-bench Verified at the time.
- In a Slack example, a concise response format used about a third of the tokens of the detailed one.
- Tool servers rewritten with Claude's help beat the human-written versions on held-out tasks (the article shows this in charts, without exact figures).

## The architect's takeaway

Treat tool descriptions and tool outputs as part of the prompt. They deserve the same review, versioning and evals as code. A bad tool name costs accuracy on every call.

## Teach it in 10 minutes

1. Show two tool lists for a calendar: five CRUD tools versus one `schedule_event`. Ask which one an agent will misuse.
2. Show a tool result that returns `{"id": "U0412"}` and one that returns the person's name. Ask what the agent does next in each case.
3. Draw the loop and point out step 4: the agent improving its own tools.

## Check yourself

<details>
<summary>1. Why should an eval task need several tool calls?</summary>

Real agent work chains tools. Single-call tasks miss the failures that matter, such as picking the wrong tool second or losing an ID between calls.
</details>

<details>
<summary>2. What is the point of a held-out task set here?</summary>

To make sure the improved tools help on tasks you did not tune them on, instead of memorising the ones you looked at.
</details>
