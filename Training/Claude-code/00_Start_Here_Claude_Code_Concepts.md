# Module 7, Part A: Claude Code in Plain Language

**Time:** 30 to 40 minutes. **You need:** nothing installed yet. Read this before the labs.

By the end of this page you can explain, in your own words:
1. How Claude Code differs from a chat window.
2. The loop it runs, and where you stay in control.
3. Why context is the resource you manage.
4. What each file in a `.claude/` folder is for, and which ones are *enforced*.

---

## 1. Chat window versus coding agent

In Modules 1 to 3 you copied code into a chat and pasted the answer back. Claude Code works the other way round: it sits **inside your project** and does the reading, editing and testing itself, while you watch and decide.

```mermaid
flowchart LR
    subgraph Chat["Chat window (Modules 1-3)"]
        direction TB
        Y1[You copy code in] --> C1[Claude answers]
        C1 --> Y2[You paste it back]
        Y2 --> Y3[You run the tests]
    end
    subgraph Agent["Claude Code (this module)"]
        direction TB
        Y4[You state the goal] --> C2[Claude reads the files]
        C2 --> C3[Claude edits and runs the tests]
        C3 --> Y5[You review the diff]
    end
    Chat -. "same model, different job" .-> Agent
```

> **IT analogy:** a chat window is a colleague on the phone. Claude Code is the same colleague sitting at your keyboard, asking before anything risky.

---

## 2. The agent loop

![The Claude Code agent loop: gather context, take action, verify, repeated until the job is done](images/agent-loop.svg)

Every request runs the same three-step loop until the job is done:

| Step | What Claude does | Tools you will see |
|---|---|---|
| **1. Gather context** | Finds and reads the files that matter | `Read`, `Grep`, `Glob`, `Explore` subagent |
| **2. Take action** | Changes files or runs commands | `Edit`, `Write`, `Bash` (or `PowerShell` on Windows) |
| **3. Verify** | Runs the check and reads the result | `Bash(python -m pytest -q)` |

The single most useful thing you can give Claude is **a check it can run**, such as a test command. With one, it can loop until the check passes. Without one, *you* become the test suite.

```mermaid
sequenceDiagram
    autonumber
    actor You
    participant CC as Claude Code
    participant P as Your project
    You->>CC: "fix the failing test"
    CC->>P: Read contract_alerts.py, tests
    P-->>CC: file contents
    CC->>You: Edit contract_alerts.py? (permission prompt)
    You-->>CC: Yes
    CC->>P: Edit file
    CC->>P: Bash: python -m pytest -q
    P-->>CC: 5 passed
    CC-->>You: Fixed. Here is the diff and the test output
```

---

## 3. Who is in control: permission modes

![Permission modes from plan to bypass, with dontAsk for CI](images/permission-modes.svg)

- In a terminal, current versions of Claude Code start in **auto** mode: Claude acts, and a background safety check reviews each step. That is efficient, but you won't *see* many approvals.
- For learning, the labs start Claude with `claude --permission-mode manual` so every edit and command asks you first. Then you switch modes on purpose with `Shift+Tab`.
- `Esc` interrupts Claude at any time. `/rewind` (or `Esc` twice on an empty prompt) undoes Claude's file edits back to an earlier point.

---

## 4. Context: the resource you manage

Claude's "working memory" for a session is its **context window**. Everything goes in it: your CLAUDE.md, the list of tools and skills, every file Claude reads, every command output. When it fills up, older detail gets summarised.

```mermaid
pie showData
    title What fills the context window in a typical lab session (illustrative)
    "Conversation and tool output" : 55
    "Files Claude read" : 25
    "System prompt and tool list" : 12
    "CLAUDE.md, rules, skill list" : 8
```

| Command | What it does | When to use it |
|---|---|---|
| `/context` | Shows the usage grid and what is loaded | "Why is Claude forgetting things?" |
| `/compact [focus]` | Summarises the conversation to free space | Long task, same topic |
| `/clear` | Starts a fresh conversation | New, unrelated task |
| Subagent | Does the reading in *its own* context, returns a summary | Big searches, reviews |

---

## 5. The workflow that avoids solving the wrong problem

```mermaid
flowchart LR
    E["1. Explore<br/>plan mode, read only"] --> P["2. Plan<br/>written, editable (Ctrl+G)"]
    P --> I["3. Implement<br/>against the plan"]
    I --> V{"Tests pass?"}
    V -- no --> I
    V -- yes --> C["4. Commit<br/>descriptive message"]
    P -. "small, obvious fix?<br/>skip planning" .-> I
```

Use plan mode when the scope is unclear, several files change, or you don't know the code well. Skip it for a one-line fix.

---

## 6. What goes where: the `.claude/` toolkit

![The Claude Code toolkit: CLAUDE.md, rules, skills, subagents, MCP servers, hooks, permissions, plugins](images/what-goes-where.svg)

```mermaid
flowchart TB
    subgraph start["Loaded when the session starts"]
        CM["CLAUDE.md<br/>project facts, commands"]
        R1["Rules without paths"]
        SL["Skill names and descriptions"]
        MT["MCP tool list"]
    end
    subgraph demand["Loaded only when needed"]
        RP["Rules with paths:<br/>when Claude touches a matching file"]
        SK["Full SKILL.md:<br/>when you type /name or Claude picks it"]
        SA["Subagent:<br/>runs in its own context"]
    end
    subgraph always["Applied by Claude Code on every call"]
        HK["Hooks"]
        PR["Permission rules<br/>allow / ask / deny"]
    end
    start --> demand
    demand --> always
```

A project you will build in the labs ends up like this:

```text
claude-code-lab/
├── CLAUDE.md                     # Lab 3  project memory (keep under 200 lines)
├── SPEC.md                       # Lab 9  written by Claude after interviewing you
├── .mcp.json                     # Lab 5  MCP servers shared with the team
└── .claude/
    ├── settings.json             # Lab 6, 8  hooks and permission rules
    ├── hooks/protect_tests.py    # Lab 6  the script the hook runs
    ├── agents/code-reviewer.md   # Lab 4  a read-only reviewer subagent
    ├── skills/contract-review/   # Lab 5  domain know-how
    ├── skills/fix-bug/           # Lab 7  your own /fix-bug command
    └── rules/testing.md          # Lab 8  rules for test files only
```

---

## 7. Advisory versus enforced: the most important idea in this module

![Advisory controls (prompt, CLAUDE.md, rules, skills) versus enforced controls (hooks, deny rules, tests, CI)](images/advisory-vs-enforced.svg)

CLAUDE.md, rules and skills are **read by the model**. It nearly always follows them, but nothing guarantees it. Hooks and permission rules are **run by Claude Code itself**, every time.

```mermaid
sequenceDiagram
    participant M as Claude (model)
    participant H as Claude Code (harness)
    participant S as protect_tests.py
    M->>H: Edit tests/test_contract_alerts.py
    H->>S: PreToolUse event as JSON on stdin
    S-->>H: exit code 2 + "Blocked: fix the code instead"
    H-->>M: Tool call blocked, with the reason
    M->>H: Edit contract_alerts.py
    H->>S: PreToolUse event
    S-->>H: exit code 0
    H->>H: Edit runs
```

Use advisory controls for preferences and judgement calls. Use enforced controls for anything that must *never* (or *always*) happen.

---

## 8. Glossary

| Term | Plain meaning |
|---|---|
| **Agentic** | Works in a loop: decides the next step, acts, checks, repeats |
| **Tool call** | One action Claude asks to take, such as `Read` or `Bash` |
| **Permission mode** | How much Claude may do before asking you |
| **Context window** | Claude's working memory for this session |
| **CLAUDE.md** | A Markdown file of project facts Claude reads every session |
| **Rule** | A topic file in `.claude/rules/`; with `paths:` it loads only for matching files |
| **Skill** | A folder with `SKILL.md`: know-how or a workflow, loaded on demand; also how you make `/commands` |
| **Subagent** | A helper with its own context window, tools and instructions |
| **Hook** | A script Claude Code runs at a lifecycle event (before a tool, after a tool, at stop...) |
| **MCP server** | A program that gives Claude tools from another system (Module 6) |
| **Plugin** | A package of skills, agents, hooks and MCP servers you can install and share |
| **Headless mode** | Running Claude Code from a script with `claude -p "..."`: no chat window, same agent loop, works with a Pro plan |
| **Agent SDK** | A Python or TypeScript library that runs the same agent loop from your own code; signs in with an API key |
| **Usage limit** | On a Pro plan, how much you can use Claude in a five-hour window and in a week; `/usage` shows it |

---

## Checkpoint quiz A

Answer before you start the labs. Answers are at the bottom.

1. Claude Code says "All tests pass". What should you ask for before you believe it?
2. You start `claude` in a terminal and it edits a file without asking. Is something broken?
3. Your CLAUDE.md says "NEVER edit the test files", and Claude edits one anyway. Which control would make that impossible?
4. Which command frees context but keeps working on the same task, and which one starts over?
5. Where would you put a 40-line checklist for reviewing vendor contracts that you only need now and then: CLAUDE.md or a skill? Why?
6. A subagent reads 30 files. How much of that lands in your main conversation?

<details>
<summary>Answers</summary>

1. The evidence: the command it ran and its output (for example `python -m pytest -q` ending in `5 passed`).
2. Probably not. Recent versions start in auto mode in a terminal when auto mode is available to you. Start with `claude --permission-mode manual` to approve each step, or press `Shift+Tab` to change mode.
3. A `PreToolUse` hook that exits with code 2 for that path (Lab 6), or a `permissions.deny` rule for `Edit` on that path. Both are enforced by Claude Code.
4. `/compact` keeps going with a summary; `/clear` starts a fresh conversation.
5. A skill. CLAUDE.md loads in every session and costs context every time; a skill's full text loads only when it's used.
6. Only the subagent's final summary. The 30 files stay in the subagent's own context.

</details>

**Next:** [Lab guide](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md), starting with Lab 1.
