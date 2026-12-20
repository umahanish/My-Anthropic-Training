# Lesson 7.4b: Use the right model for each job (lead, reviewer and a Haiku team)

**Module 7, extends topics 7.4 Subagents and 7.7 Advanced Context Control** · 45 minutes (15 min lesson, 30 min lab) · Works on a **Pro** plan

> **You'll learn to:** split one coding task across models so that a cheap, fast model does the searching, a mid-size model does the editing, and the strongest model only checks the plan and the result.
> **You'll build:** three Haiku subagents and one Opus reviewer subagent in `.claude/agents/`, then use them to fix the bug in the lab project.

| Part | File | Time |
|---|---|---|
| Lesson (this page) | `README.md` | 15 min |
| Lab | [`LAB.md`](LAB.md) | 30 min |
| Reference answer | [`agents/`](agents/) | for checking your work |
| Checker | `python check_agents.py --path ~/routing-lab` | 1 min |
| Trainer notes | [`TRAINER_NOTES.md`](TRAINER_NOTES.md) | for the trainer |

---

## 1. Why this matters

Every request Claude Code makes counts against your plan's usage limit. On a Pro plan the limit is shared with claude.ai and resets every 5 hours, with a weekly cap on top. Most of the turns in a coding task are routine: find a file, search for a name, run the tests. The turns that decide whether the task succeeds are few: choosing the approach, getting unstuck, and checking the finished work.

So the efficient set-up gives each kind of turn to the smallest model that does it well:

| Job | Model | Why |
|---|---|---|
| Search, map the repo, find call sites | **Haiku** | Fast and the lightest on your usage. Searching needs little reasoning. |
| Edit code and run tests (the lead) | **Sonnet** | Strong at well-scoped coding, lighter than Opus. |
| Check the plan and the finished diff | **Opus** | The best judgement, used only two or three times per task. |

Claude Code's default model on Pro is Opus 5.5. That is the right default when you aren't sure. This lesson is about what to do when you want the same quality on less usage.

## 2. The pattern

![Lead, reviewer and Haiku team](images/model-routing.svg)

```mermaid
flowchart TB
    U([You]) --> L["Lead: main session<br/>claude --model sonnet --effort high<br/>edits code, runs tests"]
    L -- "1. before a plan" --> R["plan-reviewer subagent<br/>model: opus, read-only<br/>never writes code"]
    R -- advice --> L
    L -- "2. delegate searches (in parallel)" --> M["repo-mapper<br/>model: haiku"]
    L --> F["call-site-finder<br/>model: haiku"]
    L --> A["test-auditor<br/>model: haiku<br/>isolation: worktree"]
    M -- short summary --> L
    F -- short summary --> L
    A -- short summary --> L
    L -- "3. before done" --> R
```

1. **The lead** is your main session. It runs on Sonnet with `--effort high`, so it thinks harder about each edit. It is the only one that edits files.
2. **The reviewer** runs on Opus. The lead asks it to check the plan before editing and the diff before saying "done". It has read-only tools, so it can't write code even if it wanted to.
3. **The Haiku team** does the reading. Each subagent works in its own context window and hands back only a short summary, so the lead's context stays small (that's topic 7.7). The test auditor runs in its own git worktree, a clean copy of the repo, so whatever it does can't touch your working files.

## 3. The Claude Code features behind it

All of these are documented Claude Code features and all of them work on Pro.

| Feature | How you use it | Docs |
|---|---|---|
| Choose the main model | `claude --model sonnet`, or `/model sonnet` in a session | [Model configuration](https://code.claude.com/docs/en/model-config) |
| Set effort | `claude --effort high`, or `/effort high`. Levels: `low`, `medium`, `high`, `xhigh`, `max`. Sonnet 5.5 and Haiku 5.5 default to `medium` | [Model configuration](https://code.claude.com/docs/en/model-config) |
| A model per subagent | `model: haiku` (or `sonnet`, `opus`, `inherit`) in the subagent's front matter | [Subagents](https://code.claude.com/docs/en/sub-agents) |
| Effort per subagent | `effort: low` in the subagent's front matter | [Subagents](https://code.claude.com/docs/en/sub-agents) |
| Read-only subagent | `tools: Read, Grep, Glob` (leave out `Edit` and `Write`) | [Subagents](https://code.claude.com/docs/en/sub-agents) |
| Isolated copy of the repo | `isolation: worktree`. It starts from your default branch, not from your uncommitted changes, so commit first | [Subagents](https://code.claude.com/docs/en/sub-agents) |
| Parallel work | Ask for several subagents at once. They run in the background while you keep working | [Subagents](https://code.claude.com/docs/en/sub-agents) |
| Plan with Opus, build with Sonnet | `/model opusplan`: Opus in plan mode, Sonnet when it executes | [Model configuration](https://code.claude.com/docs/en/model-config) |

A subagent file looks like this:

```markdown
---
name: repo-mapper
description: Maps the repository layout and says which files matter for a task. Use first, before planning a change.
tools: Read, Grep, Glob
model: haiku
effort: low
---

You map a repository for a busy lead developer. ...
```

The `description` tells the lead **when** to delegate. The body is the subagent's own instructions.

## 4. Fact check: what in the screenshot is real?

This lesson started from a widely shared "Claude Code subagent tip" picture. Most of it is real, but two parts need care. Checked against Claude Code's docs on 20 December 2026.

| In the picture | Real? | What to know |
|---|---|---|
| Sonnet 5.5 as the lead, `--model sonnet`, effort high | ✅ Real | As shown. |
| Haiku 5.5 subagents for search, grep and audit | ✅ Real | `model: haiku` in each subagent file. |
| "audit runs in a worktree" | ✅ Real | `isolation: worktree`. |
| Subagents report back to the lead, which reviews and verifies | ✅ Real | Subagents return a summary to the main conversation. |
| Opus 5.5 "advisor on call", `claude --model sonnet --advisor opus` | ⚠️ Real but retiring | The **advisor tool** exists (`/advisor opus`, or the `--advisor` flag, which isn't listed in `claude --help`). Claude decides when to consult it, usually before a plan, on a repeated error and before done, and it only gives advice. **But it's deprecated and turns off on 5 January 2027 for Claude subscriptions and Console accounts.** Anthropic recommends one strong model with `/model` instead. This lesson builds the same idea with an Opus reviewer subagent, which keeps working. |
| "JEV fork layer" with scores like 0.81 sharp, 0.55 split | ❌ Not part of Claude Code | Jev is a separate, paid decision model from another company (TypeSafe AI). You'd have to wire it in yourself with hooks or scripts that call its API. The scores and the "sharp runs in code, split goes to Sonnet" routing come from that set-up, not from Claude Code. Claude Code's own way to make a fixed decision in code is a **hook** (Lab 6). |
| "766k tokens read", "7 calls", progress bars, status line | 🎨 Illustration | Made-up numbers for the picture. Use `/usage` to see your real figures. |

**Lesson for your own work:** a screenshot is a claim. Before you copy a set-up into your team's repo, check each flag in the docs.

## 5. When to use it, and when not to

| Use the pattern when | Skip it when |
|---|---|
| The task touches many files and needs a lot of searching | The task is a one-line fix |
| You keep running out of usage on long sessions | Every step needs deep reasoning (stay on Opus) |
| You want an independent check before you commit | You're exploring and don't know the task yet |

Three rules that save the most usage:

1. **Ask for the summary you need.** "Return at most 10 lines" keeps subagent reports small. Big reports fill the lead's context anyway.
2. **Don't send Opus the routine turns.** Ask the reviewer twice: plan and finish. Not after every edit.
3. **Check before and after.** Run `/usage` at the start and end of the task and compare.

## 6. Quick quiz

1. Which model should map the repository, and why?
2. Your reviewer subagent has `tools: Read, Grep, Glob, Edit`. What's wrong?
3. The test auditor runs in a worktree but doesn't see your fix. Why?
4. A colleague tells the team to start every session with `--advisor opus`. What do you tell them?
5. What does the "JEV fork layer" in the picture need that Claude Code doesn't give you?

<details>
<summary>Answers</summary>

1. Haiku: searching and listing files needs little reasoning, and Haiku is the lightest on usage.
2. It can edit files. A reviewer should be read-only so it advises and the lead decides.
3. A worktree subagent starts from your default branch, not from uncommitted changes. Commit the fix first.
4. The advisor tool turns off on 5 January 2027 for subscriptions. Use an Opus reviewer subagent, `/model opusplan`, or just Opus as the main model.
5. A separate paid service from another company, wired in with your own hooks or scripts.

</details>

---

Next: [`LAB.md`](LAB.md).
