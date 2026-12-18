# 07. Code execution with MCP: tools as a code library

> **Source:** [Code execution with MCP: Building more efficient agents](https://www.anthropic.com/research/code-execution-with-mcp), Anthropic Engineering, November 4, 2025.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** instead of calling MCP tools one by one through the model, show the servers to the agent as a folder of code modules and let it write a script that calls them.

**Where it fits:** Module 6, next to card 06. Module 4's code execution project (`project_code_exec.py`) already shows the code execution tool on a CSV; this card connects that idea to MCP. New to the course.

## The picture

```mermaid
flowchart LR
    subgraph Before["Direct tool calls"]
        M1["Model"] -->|"call get_transcript"| G1["Drive server"]
        G1 -->|"full transcript into context"| M1
        M1 -->|"paste transcript into update_record"| S1["CRM server"]
    end
    subgraph After["Code execution"]
        M2["Model"] -->|"reads ./servers/ tree,<br/>writes one script"| X["Sandbox runs the script"]
        X --> G2["Drive module"]
        X --> S2["CRM module"]
        G2 -->|"data stays in the sandbox"| X
        X -->|"short summary only"| M2
    end
    classDef good fill:#dcfce7,stroke:#15803d,color:#111;
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#111;
    class G1,S1 bad;
    class X good;
```

## How it works

1. Each MCP server appears as a folder, and each tool as a small typed module in it.
2. The agent lists the folders, reads only the tool files it needs, and writes code against them.
3. The script runs in a sandbox: it fetches, filters, loops and joins data there.
4. Only the result the agent asked for returns to the model.
5. Extras: sensitive fields can be swapped for placeholders before the model sees them; useful scripts can be saved as skills for next time.

## Numbers worth quoting (as Anthropic reports them)

- In the article's example, token use fell from about 150,000 to about 2,000, a 98.7% cut.
- Passing a two-hour meeting transcript through the model twice adds roughly 50,000 tokens.

## The architect's takeaway

This trades token cost for a new runtime you must secure: a code sandbox with network access to your tools. Ask three questions before adopting it: where does the code run, what can it reach, and who reviews saved scripts?

## Teach it in 10 minutes

1. Draw the "before" half. Ask the class to count how many times the transcript crosses the model.
2. Draw the "after" half. Ask what the model now has to be good at (writing correct code) and what new risk appears (running that code).
3. Link back to card 06: Programmatic Tool Calling is the hosted version of the same idea.

## Check yourself

<details>
<summary>1. Where does the 98.7% saving come from?</summary>

From two places: the model no longer loads every tool definition up front, and large intermediate data stays in the sandbox instead of passing through the context window.
</details>

<details>
<summary>2. What new control do you need that direct tool calls did not?</summary>

A sandbox for model-written code, with limits on file system, network and run time, plus a review step for any script saved for reuse.
</details>
