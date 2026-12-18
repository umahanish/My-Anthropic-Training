# 06. Advanced tool use: search, programmatic calls and examples

> **Source:** [Introducing advanced tool use on the Claude Developer Platform](https://www.anthropic.com/research/advanced-tool-use), Anthropic Engineering, November 24, 2025.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** three platform features each remove a different bottleneck when an agent has many tools: too many definitions, too much intermediate data, and malformed calls.

**Where it fits:** Module 6, after the capstone server works, as "what happens when you have 50 servers, not one". New to the course.

## The picture

```mermaid
flowchart TD
    subgraph B1["Bottleneck 1: definitions fill the context"]
        A1["All tool definitions loaded up front"] --> F1["Tool Search Tool<br/>tools marked defer_loading<br/>are found on demand"]
    end
    subgraph B2["Bottleneck 2: big intermediate results"]
        A2["Every result passes through the model"] --> F2["Programmatic Tool Calling<br/>Claude writes code that calls the tools<br/>only the final result comes back"]
    end
    subgraph B3["Bottleneck 3: wrong parameters"]
        A3["Schema says the type,<br/>not how to use it"] --> F3["Tool Use Examples<br/>1 to 5 sample inputs per tool"]
    end
    classDef fix fill:#dcfce7,stroke:#15803d,color:#111;
    class F1,F2,F3 fix;
```

```mermaid
sequenceDiagram
    participant C as Claude
    participant X as Code sandbox
    participant T as Expense tools
    C->>X: Python that loops over 20 employees
    loop for each employee
        X->>T: get_expenses(employee)
        T-->>X: line items
    end
    X->>X: filter, sum, compare with budget
    X-->>C: short result: who is over budget
```

## How it works

1. **Tool Search Tool.** Mark rarely used tools as deferred. Claude sees a search tool instead, finds what it needs, and only those definitions enter the context. Regex and BM25 search are built in; you can bring your own.
2. **Programmatic Tool Calling.** Claude writes a script that calls your tools inside a sandbox. Loops, filters and joins happen in code, so thousands of rows never reach the model.
3. **Tool Use Examples.** Add sample inputs to a tool definition to show date formats, ID styles and which optional fields go together.
4. **Pick by bottleneck.** Tool search pays off from about 10 tools or 10K tokens of definitions; programmatic calling from about three dependent calls. For a small agent, both add overhead.

## Numbers worth quoting (as Anthropic reports them)

- A five-server setup with 58 tools used about 55K tokens of definitions before any work began.
- With Tool Search, context use in the article's example fell from about 77K to about 8.7K tokens, and MCP eval accuracy rose from 49% to 74% for Opus 4.
- Programmatic calling cut average tokens on complex research tasks by 37%. In the expense example, about 200KB of raw data became about 1KB that Claude reads.
- Tool Use Examples raised correct handling of complex parameters from 72% to 90% in internal tests.

The features were released in beta. Check the [Claude docs](https://platform.claude.com/docs) for the current status and parameter names before a live demo.

## The architect's takeaway

At scale, the tool catalogue is a context problem, not just an API problem. Design for discovery (search), for data locality (process data where it lives, in code), and for clarity (examples), in that order of whichever hurts most.

## Teach it in 10 minutes

1. Ask the room how many tools their company would expose through MCP. Multiply by about 1,000 tokens each.
2. Show the first diagram and let the students match each bottleneck to a feature.
3. Walk through the sequence diagram and ask: "How many model turns did that save?"

## Check yourself

<details>
<summary>1. Your agent has 6 tools and short outputs. Should you turn on all three features?</summary>

No. Each feature adds overhead and only pays off past a certain size. Start with the biggest bottleneck you can measure; with 6 tools you may have none.
</details>

<details>
<summary>2. Which feature helps when Claude keeps sending dates as "12/18" instead of "2026-12-18"?</summary>

Tool Use Examples. The schema can say "string"; an example shows the format.
</details>
