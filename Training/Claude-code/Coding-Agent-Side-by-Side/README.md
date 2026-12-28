# Lesson 7.9b: one coding agent, two designs (LangChain Managed Agents next to Claude Code on Pro)

**Module 7, extends topics 7.6 (hooks and GitHub) and 7.9 (spec to pull request)** · 90 minutes (25 min lesson, 60 min lab, 5 min debrief) · The lab works on a **Pro** plan with **no API key**

> **You'll learn to:** read a published agent design (LangChain's "How to build a company coding agent"), name each part, and rebuild the same behaviour with Claude Code's own parts, saying plainly what carries over and what doesn't.
> **You'll build:** a demo repository where Claude Code fixes a bug and adds a feature, with project rules, a skill, a token guard, a push limit and your approval before every push and pull request. Claude opens two pull requests; you review and merge them.

| Part | File | Time |
|---|---|---|
| Lesson (this page) | `README.md` | 25 min |
| The LangChain version, run locally on Windows | [`LANGCHAIN_LOCAL_RUN.md`](LANGCHAIN_LOCAL_RUN.md) | reference (trainer demo) |
| Lab: the Claude Code version on Pro | [`LAB.md`](LAB.md) | 60 min |
| Token pattern exercise | `python token_patterns.py` | 2 min |
| Reference answer | [`solution/`](solution/) | for checking your work |
| Checker | `python check_lab.py all` | 1 min |
| Trainer notes | [`TRAINER_NOTES.md`](TRAINER_NOTES.md) | for the trainer |

---

## 1. The design we're comparing

In December 2026 LangChain published [How to build a company coding agent](https://www.langchain.com/blog/how-to-build-a-company-coding-agent). It builds an agent that takes a bug report or a small feature request, changes a repository and opens a pull request for a person to review. It runs on **LangSmith Managed Agents**: you scaffold a project with the `mda` command, write each part as a file, test it in LangSmith Studio and deploy it to LangSmith Agent Server, where Slack messages and schedules can start it.

It is a good design to study because it names every part a company coding agent needs. Claude Code has a part for nearly every one of them. The interesting lesson is in the few it doesn't.

![The blog's parts next to their Claude Code equivalents](images/side-by-side.svg)

```mermaid
flowchart LR
    subgraph LC["LangChain Managed Agents (hosted)"]
        direction TB
        L1["Slack message or schedule"] --> L2["Agent Server<br/>instructions.md + skills"]
        L2 --> L3["Middleware<br/>PII block, call limits"]
        L3 --> L4["Cloud sandbox<br/>repo cloned per conversation"]
        L4 --> L5["GitHub MCP<br/>4 tools"]
        L5 --> L6["interrupt_on<br/>person approves the PR"]
    end
    subgraph CC["Claude Code on Pro (your machine)"]
        direction TB
        C1["You in the terminal<br/>or @claude on GitHub"] --> C2["Claude Code<br/>CLAUDE.md + skills"]
        C2 --> C3["Hooks<br/>token guard, push limit"]
        C3 --> C4["Your folder<br/>git branch, optional /sandbox"]
        C4 --> C5["gh CLI or GitHub MCP"]
        C5 --> C6["ask rules<br/>you approve push and PR"]
    end
```

## 2. Part by part

"Same" means the idea and the file format carry over almost unchanged. "Close" means the behaviour is the same but the mechanism differs. "Different" means you have to design around the gap.

| Blog part | What it does there | Claude Code equivalent | Carries over? |
|---|---|---|---|
| `instructions.md` | Always-on system prompt: role, bug workflow, feature workflow, what "done" means | `CLAUDE.md` in the repository root, loaded every session | **Same.** Write it the same way: role, workflows, definition of done |
| `skills/add-a-feature/SKILL.md` | A playbook loaded only when a request asks for new behaviour; only name and description load at start | `.claude/skills/add-a-feature/SKILL.md` | **Same.** Same file name, same frontmatter, same progressive loading |
| `PIIMiddleware("github_token", ..., strategy="block")` | Stops a request that contains a GitHub token | A `UserPromptSubmit` hook (your prompt) and a `PreToolUse` hook (commands, files, MCP calls) that exit with code 2 | **Close.** Hooks block; they don't redact or mask. See section 4 for the pattern bug |
| `ModelCallLimitMiddleware(run_limit=50)` | At most 50 model calls per request | `--max-turns` on `claude -p` (headless runs, Lab 6.2) | **Close** for scripted runs. An interactive session has no turn cap, only your Pro usage limit |
| `ToolCallLimitMiddleware(tool_name="github__push_files", run_limit=5)` | At most 5 pushes per request | A `PreToolUse` hook that counts `git push` per session (`push_limit.py` in the lab) | **Close.** You write the counter yourself |
| `ensure_checkout` (`before_agent` middleware) | Clones the repository into the sandbox once per conversation | You open Claude Code in a clone you made; work happens on a branch | **Different.** No automatic clone; you choose the folder |
| `sandbox/` (LangSmith Sandboxes, `idle_ttl_seconds=600`, auth proxy) | A fresh cloud machine per conversation; secrets stay outside it | Your own machine and files. `/sandbox` limits Bash's file and network reach on macOS, Linux and WSL | **Different.** See section 3 |
| `tools/mcp.py`: GitHub MCP limited to `create_branch`, `push_files`, `create_pull_request`, `list_pull_requests` | Exactly four GitHub actions, nothing else | The `gh` CLI under permission rules, or GitHub's MCP server in `.mcp.json` (read-only URL first, Lesson 7.5b) | **Close.** You limit actions with allow, ask and deny rules instead of a tool list |
| Connections: agent-scoped or user-scoped | A service identity, or each person's own GitHub account | Claude Code always acts as **you** (your `gh` login). A service identity only via the Claude GitHub app in Actions (Lab 6.3) | **Different.** No per-user identity for a shared agent |
| `interrupt_on={"github__create_pull_request": approve/reject}` | The run pauses until a person approves the pull request | `permissions.ask` rules on `git push` and `gh pr create`: Claude Code shows the exact command and waits | **Same idea.** You see the full command, including the PR title and body |
| `memory.py`: agent memory and user memory | Shared repository facts, and each person's own preferences | Project `CLAUDE.md` (shared, in Git) and `~/.claude/CLAUDE.md` (yours only) | **Close.** Shared memory is a reviewed file, not a store the agent writes |
| `channels/slack.py` | People @mention the agent in Slack; it runs as the sender | No Pro-plan equivalent in this course. Nearest: `@claude` in a GitHub issue or PR comment (Lab 6.3) | **Doesn't carry over** on Pro |
| `schedules/pr_roundup.py` (`0 8 * * *`) | A daily run that lists open pull requests and posts to Slack | A GitHub Actions `schedule:` workflow with your Pro token ([`solution/.github/workflows/pr-roundup.yml`](solution/.github/workflows/pr-roundup.yml), optional) | **Close,** but each run uses your Pro allowance |
| Tracing in LangSmith (automatic) | Every run, model call and tool call in a web UI | The session transcript (`/export`), `claude -p --output-format stream-json`, `claude --debug` for hooks, OpenTelemetry export for metrics and events | **Close** for one person; there is no shared trace UI |
| `agent.py` model `anthropic:claude-sonnet-5`, model-agnostic harness | Any provider's model | Claude models only (`/model sonnet` keeps Pro usage down) | **Different.** Claude Code is Claude-only |
| `mda dev`, `mda deploy` | Local Studio, then a hosted server | Nothing to deploy: it runs where you are | **Different.** That is the point of each design |

## 3. What doesn't carry over

Be plain with a client about these, because they decide which design fits.

1. **A shared service.** The blog's agent is a service: many people message it in Slack, and schedules wake it with nobody watching. Claude Code is one person at a terminal. A Pro plan is for one person's own use, so a team bot belongs on API billing or a Team or Enterprise plan, not on someone's Pro login.
2. **Whose identity.** The blog can open a pull request as the requester (user-scoped) or as a service account (agent-scoped). Claude Code on your machine is always you. If a pull request must come from a bot account, use the Claude GitHub app in Actions.
3. **A managed sandbox with an auth proxy.** In the blog, each conversation gets a fresh cloud sandbox that is deleted after 10 idle minutes, and the auth proxy adds credentials only to allowed outbound requests, so the agent never sees a token. Claude Code works in your real folder, with your real credentials on the machine. `/sandbox`, a dev container or a throwaway clone narrows that, but there is no auth proxy. This is why the token guard and `Read(./.env)` deny rule matter more on the Claude Code side.
4. **Redacting instead of blocking.** LangChain's PII middleware can block, redact, mask or hash. A Claude Code hook can block a prompt or a tool call, but it doesn't rewrite your prompt. A `PostToolUse` hook runs after a command has already printed its output, so it can't hide a token that `cat .env` showed. Keep secrets out of files Claude reads.
5. **Hard limits on interactive work.** `--max-turns` caps a scripted run, but an interactive session runs until you stop it or your usage limit does.
6. **Policy that people can't switch off.** In the blog, middleware is code, changed through code review. In Claude Code, `.claude/settings.json` is also reviewed in a pull request, but a developer can add their own local settings. Only managed settings (Team or Enterprise, Module 9) enforce a policy on everyone. Deny rules also match a command from its start, so `git push origin main --force` gets past `Bash(git push --force *)`. Pair them with GitHub branch protection, which no local setting can bypass.

## 4. The token guardrail lesson

The blog's guard is one line:

```python
PIIMiddleware("github_token", detector=r"ghp_[A-Za-z0-9]{36}", strategy="block")
```

That pattern matches **classic** personal access tokens only: `ghp_` and 36 letters or digits. GitHub recommends **fine-grained** tokens, which start with `github_pat_`, and the course's own LangChain run used one. The guard lets it straight through. So do GitHub's other token types (`gho_`, `ghu_`, `ghs_`, `ghr_`) and Anthropic keys (`sk-ant-...`). Run the comparison yourself:

```bash
python token_patterns.py
```

```text
Token kind     Blog pattern   Course pattern
classic        caught         caught
fine-grained   MISSED         caught
oauth          MISSED         caught
app-server     MISSED         caught
anthropic      MISSED         caught
```

The course pattern, used in the lab's hook and in `token_patterns.py`:

```python
TOKEN = re.compile(
    r"\b(?:"
    r"gh[pousr]_[A-Za-z0-9]{36,}"        # classic, OAuth, app user, app server, refresh
    r"|github_pat_[A-Za-z0-9_]{40,}"     # fine-grained
    r"|sk-ant-[A-Za-z0-9_-]{20,}"        # Anthropic API key or setup-token token
    r")"
)
```

The same fix on the LangChain side (not run in this course, because it needs an Anthropic API key):

```python
PIIMiddleware(
    "github_token",
    detector=r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b",
    strategy="block",
),
```

Three things to take away:

- **A guard is only as good as its pattern.** Test it against every format you actually use, not only the one in the example. `token_patterns.py` builds fake tokens of each kind at run time, so the course files hold nothing a secret scanner would flag.
- **Shape-based patterns catch shapes, not secrets.** They will miss a token someone split across two lines, and they can't tell a real token from a fake one. GitHub's own secret scanning and push protection check real tokens; use both.
- **The best guard is not having the token there.** The blog's auth proxy keeps tokens out of the sandbox. On the Claude Code side, `gh auth login` keeps the token in your system's credential store, so you never paste it, and Claude never needs to see it.

## 5. For architects: which design when

| Question | Hosted agent (LangChain Managed Agents) | Developer agent (Claude Code) |
|---|---|---|
| Who starts it? | Anyone in Slack, a schedule, a webhook | The developer at their keyboard, or a GitHub comment |
| Whose identity? | User-scoped or a service account | The developer |
| Where does code run? | A managed cloud sandbox per conversation | The developer's machine (or an Actions runner) |
| Where is policy enforced? | Middleware in the agent's code, reviewed once for everyone | Per repository settings, enforced company-wide only with managed settings |
| How is it paid for? | Model API tokens plus a LangSmith plan for deployment | A seat per developer (Pro, Max, Team, Enterprise); API billing for automation at scale |
| Best for | A team service: triage bugs from a channel, nightly maintenance, many users | Developers who want an agent inside their own workflow, with full visibility |

Most companies end up with both: developers use a developer agent day to day, and a platform team runs a few hosted agents for shared, repeatable jobs. Your job as the architect is to give both the same guardrails (approved tools, token handling, a person approving every merge) and to decide who owns each.

## 6. Quick quiz

1. Which Claude Code file plays the role of the blog's `instructions.md`, and which plays the role of `skills/add-a-feature/SKILL.md`?
2. What is the Claude Code equivalent of `interrupt_on` for `github__create_pull_request`, and why is `ask` better than `allow` here and `deny` worse?
3. Name two token formats the blog's `ghp_[A-Za-z0-9]{36}` pattern misses.
4. Why does the token guard matter more for Claude Code on your laptop than for the blog's agent in its sandbox?
5. A client wants a coding agent that anyone in their Slack can ask for a fix. Which design fits, and which part of the Claude Code version doesn't carry over?

Answers are in [`TRAINER_NOTES.md`](TRAINER_NOTES.md#quiz-answers).

## Fact-check notes

The blog's parts, code names and pricing lines are from the post itself, read on **28 December 2026** (page copy dated 27 December 2026). The local LangChain run, its Windows gotchas and the HTTP 403 on a free plan are from the course author's own run on 28 December 2026, recorded in [`LANGCHAIN_LOCAL_RUN.md`](LANGCHAIN_LOCAL_RUN.md). Claude Code features (permission rules, `UserPromptSubmit` and `PreToolUse` hooks, skills, `--max-turns`, `/sandbox`) are the ones Module 7's earlier labs already use, plus the Claude Code documentation pages on hooks, settings and sandboxing. Token prefixes are GitHub's published formats; the fake tokens are not valid tokens.
