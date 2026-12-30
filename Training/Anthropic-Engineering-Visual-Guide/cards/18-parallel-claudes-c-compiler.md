# 18. Building a C compiler with a team of parallel Claudes

> **Source:** [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/research/building-c-compiler), Anthropic Engineering, February 5, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** 16 Claude Code agents, with no central orchestrator, coordinated only through a shared git repo and lock files to build a Rust C compiler that compiles the Linux kernel.

**Where it fits:** Module 7 capstone discussion or Module 8 close, as a case study of agents at scale. Contrast it with card 02, where a lead agent coordinates. New to the course.

## The picture

```mermaid
flowchart TD
    subgraph Shared["Shared bare git repo"]
        LOCK["current_tasks/<br/>one lock file per claimed task"]
        CODE["Compiler source and tests"]
    end
    A1["Agent 1<br/>own container, own clone"] -->|"claim, pull, merge, push"| Shared
    A2["Agent 2"] -->|"claim, pull, merge, push"| Shared
    A3["Agent ..."] -->|"claim, pull, merge, push"| Shared
    A16["Agent 16"] -->|"claim, pull, merge, push"| Shared
    LOOP["Bash loop restarts a session<br/>in a fresh container when one ends"] -.-> A1
    GCC["GCC as reference compiler<br/>splits the kernel build into many small jobs"] -.-> Shared
    CI["CI: new commits may not<br/>break passing tests"] -.-> Shared
```

## How it works

1. **Endless loop.** A script restarts Claude Code in a fresh container whenever a session ends, so work continues without a person.
2. **Claim by file.** An agent writes a lock file for the task it takes. If two agents claim the same task, the git conflict makes one of them choose another.
3. **No boss.** There is no orchestrator. Each agent picks the most obvious next problem and talks to the others only through the repo.
4. **Tests steer everything.** The author found the test suite has to be nearly perfect, because the agents will solve exactly what the tests measure. CI was added so new commits could not break old features.
5. **Design output for the model.** Test runs print only a few lines, put details in log files that are easy to search, and offer a fast mode that runs a random sample.
6. **Unblock parallel work.** When all agents hit the same kernel bug, GCC compiled most files and the new compiler only some, so agents could fix different files at once.

## Numbers worth quoting (as Anthropic reports them)

- About 2,000 Claude Code sessions over two weeks, roughly $20,000 in API costs.
- About 2 billion input tokens and 140 million output tokens.
- Result: about 100,000 lines of Rust with no dependencies, building Linux 6.9 on x86, ARM and RISC-V, and passing about 99% of most test suites.
- Limits: it still calls GCC for 16-bit real-mode code, has no assembler or linker of its own, and its output is slower than GCC's.

## The architect's takeaway

At this scale, the human's job moves from writing code to designing the environment: the test oracle, the coordination mechanism, the output format agents read, and the way big tasks are split. Version control becomes the message bus.

## Teach it in 10 minutes

1. Ask: "How would 16 developers coordinate with no manager and no chat?" Lead them to the shared repo and task locks.
2. Draw the diagram and ask what happens when every agent hits the same bug, then reveal the GCC split.
3. Compare with card 02: lead agent versus no lead. Ask which suits their team's work.

## Check yourself

<details>
<summary>1. What stops two agents from working on the same task?</summary>

The lock file in current_tasks. If both write one, git reports a conflict and the second agent picks a different task.
</details>

<details>
<summary>2. Why did the test output need to be short?</summary>

Long output fills the agent's context window. Short summaries plus searchable log files let the agent find the error without reading everything.
</details>
