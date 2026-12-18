# 09. Harnesses for long-running agents: initializer and coding sessions

> **Source:** [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents), Anthropic Engineering, November 26, 2025.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** when work spans many context windows, make each session behave like a new shift worker: read the handover notes, do one feature, test it, commit, and update the notes.

**Where it fits:** Module 8, after the agent loop, as the bridge to Module 7's hooks and git habits. New to the course. (The Agentic-System-Design repo's agent harness module covers compaction and subagents, not this handover pattern.)

## The picture

```mermaid
flowchart TD
    P["User prompt:<br/>build a claude.ai clone"] --> I["Session 1: initializer agent"]
    I --> F1["init.sh<br/>starts the dev server"]
    I --> F2["claude-progress.txt<br/>handover notes"]
    I --> F3["feature list in JSON<br/>200+ features, all failing"]
    I --> F4["first git commit"]
    F1 & F2 & F3 & F4 --> S["Session N: coding agent"]
    S --> S1["1. Read git log and progress notes"]
    S1 --> S2["2. Pick the top unfinished feature"]
    S2 --> S3["3. Run init.sh and a quick end-to-end test"]
    S3 --> S4["4. Build one feature"]
    S4 --> S5["5. Test it like a user, in a browser"]
    S5 --> S6["6. Set passes = true, commit, update notes"]
    S6 -->|"next session"| S
    classDef file fill:#fef3c7,stroke:#b45309,color:#111;
    class F1,F2,F3,F4 file;
```

## How it works

1. **Two failure patterns** started this: the agent tried to build too much at once and ran out of context mid-feature, and later sessions declared the project done after seeing partial progress.
2. **The initializer** runs once and turns a one-line request into an environment: a start script, a notes file, a detailed feature list and a first commit.
3. **The feature list is JSON** with a `passes` field that coding agents may change, and nothing else. The authors found models overwrite JSON less often than Markdown.
4. **Every coding session starts the same way:** orient from git and notes, start the app, check nothing is already broken, then work on one feature.
5. **Test like a user.** Agents marked features done after unit tests or curl checks. Browser automation that clicks through the app caught far more bugs.

## Numbers worth quoting (as Anthropic reports them)

- The feature list for the claude.ai clone held more than 200 features, all marked failing at the start.

## The architect's takeaway

Compaction keeps one session alive; it does not give you continuity across days. Continuity comes from artifacts outside the model: a task list with a strict schema, a progress log, and version control. Design those like an API between shifts.

## Teach it in 10 minutes

1. Ask: "You join a project mid-way with no memory. What do you read first?" Students will say the ticket board, the git log and the handover notes.
2. Draw the four files the initializer writes and map each to that answer.
3. Walk the six-step loop and ask which step stops the agent from claiming "done" too early (steps 5 and 6).

## Check yourself

<details>
<summary>1. Why may the coding agent change only the passes field?</summary>

So it cannot quietly delete or reword features to make the list look finished. The list stays the source of truth for what "done" means.
</details>

<details>
<summary>2. Why run an end-to-end test before starting new work?</summary>

The previous session may have left the app broken. Finding that first avoids building on top of a hidden failure.
</details>
