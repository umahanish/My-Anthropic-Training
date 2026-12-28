# The LangChain version, run locally on Windows

**For the trainer demo, not the student lab.** This is how the course author ran the blog's coding agent on a Windows laptop on 28 December 2026, with every problem met on the way and its fix. Students do the Claude Code version in [`LAB.md`](LAB.md), which needs no API key.

> **Costs before you start.** The LangChain version calls the model through the **Anthropic API**, so it needs an `ANTHROPIC_API_KEY` with pay-as-you-go credit, even for a local run. A Claude Pro plan doesn't cover it. LangSmith's free Developer plan is enough for steps 1 to 5; step 6 needs **LangSmith Plus**.

## What works on which plan

| What | Needs | Worked on 28 Dec 2026? |
|---|---|---|
| `mda init`, `uv sync`, `mda dev`, LangSmith Studio, traces | Free LangSmith Developer account, Anthropic API key with credit | ✅ Yes |
| The agent, its instructions, the `add-a-feature` skill, middleware limits, the sandbox | Same | ✅ Yes |
| `mda connections create` (the GitHub credentials the agent's MCP tools use) | LangSmith Deployment, which comes with **LangSmith Plus** | ❌ HTTP 403 on the free plan |
| GitHub MCP tools: branch, push, pull request | A connection, so Plus | ❌ Not reached |
| `mda deploy`, Slack channel, schedules (they run on LangSmith Agent Server) | Plus | ❌ Not tried |

The blog says, as read on 28 December 2026: "You can try LangSmith Agent Server for free with a LangSmith Plus account through December 31, 2026," and "Already have a free developer account? You can upgrade to Plus at no cost too." Check LangSmith's pricing page for what Plus costs after that date before you plan a class around it.

## Before you start

| Item | Notes |
|---|---|
| Windows PowerShell | Every command below is PowerShell |
| [uv](https://docs.astral.sh/uv/) | Python package and project manager the blog uses (`uv --version` to check) |
| An Anthropic API key | From the [Claude Console](https://platform.claude.com). Pay-as-you-go; set a low spend limit there |
| A LangSmith account and API key (a personal access token works too) | Free Developer plan. Note your region from the web address you sign in at (step 2) |
| A GitHub fine-grained token (only for step 6) | Limited to **one** demo repository, contents and pull requests read and write, short expiry. Never paste it into a chat or a file in Git |

## Step 1: scaffold the project

```powershell
mkdir C:\AI-Training; cd C:\AI-Training
uvx --from managed-deepagents mda init coding-agent
cd coding-agent
```

You get the blog's layout: `agent.py`, `instructions.md`, `skills/`, `sandbox/`, `middleware/`, `tools/mcp.py`, `channels/`, `schedules/` and `memory.py`.

## Step 2: the `.env` file and the region gotcha

Create `.env` in `C:\AI-Training\coding-agent` (it is in `.gitignore`; keep it that way):

```text
ANTHROPIC_API_KEY=<your Anthropic API key>
LANGSMITH_API_KEY=<your LangSmith API key>
LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com
```

**Gotcha 1, region.** LangSmith has more than one region, and the API address must match the one your account is in. If you sign in at `aws.smith.langchain.com`, your API is `https://aws.api.smith.langchain.com` and you need the `LANGSMITH_ENDPOINT` line. If you sign in somewhere else, use that region's API address instead. A wrong region shows up as "unauthorized" errors even though the key is right.

**Gotcha 2, the key leaks into Claude Code.** Don't set `ANTHROPIC_API_KEY` in your PowerShell profile or your Windows user variables. Claude Code reads that variable too and would bill the API key instead of your Pro plan (see [`../PRO_PLAN.md`](../PRO_PLAN.md)). Keeping it in this project's `.env` keeps it here.

## Step 3: the retired model

**Gotcha 3.** Open `agent.py` and look at the model string. The blog shows `anthropic:claude-sonnet-5`. On the course run, `agent.py` had `claude-sonnet-4-5`, which is retired and fails. Change it to a current model:

```python
model="anthropic:claude-sonnet-5-6",
```

`claude-sonnet-5-6` worked on 28 December 2026.

## Step 4: install and run locally

```powershell
uv sync
uv run mda dev
```

`mda dev` starts the agent locally and prints a LangSmith Studio address. Open it, send a message such as "What does this repository do?", and watch the trace: every model call, tool call and middleware step is listed.

## Step 5: run it without GitHub (what the course demo uses)

Without a connection the GitHub MCP tools can't start, so take them out and keep everything else:

1. In `tools/mcp.py`, remove (or comment out) the GitHub server entry.
2. In `agent.py`, remove the `interrupt_on` entry for `github__create_pull_request` and the `ToolCallLimitMiddleware` for `github__push_files`, since those tools no longer exist.
3. In `middleware/checkout_codebase.py`, set the repository placeholder to the HTTPS address of a **public** demo repository.
4. `uv run mda dev` again.

Students can now see the agent, the sandbox, the `add-a-feature` skill, the middleware limits and the Studio traces. The agent clones the public repository into its sandbox and changes files there. It can't push or open a pull request: that is the part the lab does with Claude Code.

> The course ran steps 1 to 4 on 28 December 2026. Step 5's three edits follow from the blog's file layout and weren't re-run after that day; if `mda dev` reports a missing tool, search `agent.py` for any other `github__` name and remove it the same way.

## Step 6: the GitHub connection (needs LangSmith Plus)

`mda connections create` stores the GitHub credentials in your LangSmith workspace. It needs your workspace id first.

**Gotcha 4, the workspace id.** Values in `.env` are not set in your PowerShell session, so set the two you need for this terminal only, then ask the API:

```powershell
$env:LANGSMITH_ENDPOINT = "https://aws.api.smith.langchain.com"
$env:LANGSMITH_API_KEY  = "<your LangSmith API key>"
Invoke-RestMethod -Uri "$env:LANGSMITH_ENDPOINT/api/v1/workspaces" -Headers @{ "x-api-key" = $env:LANGSMITH_API_KEY }
```

Copy the `id` of your workspace into `.env` as `LANGSMITH_WORKSPACE_ID=<id>`, close this terminal (so the key doesn't linger), open a new one and run:

```powershell
uv run mda connections create
```

**Gotcha 5, the plan.** On a free Developer plan this fails with:

```text
LangSmith Deployment is not enabled for this organization (HTTP 403)
```

That is the plan, not your set-up. Connections, `mda deploy`, the Slack channel and schedules all need LangSmith Deployment, which comes with Plus.

## Step 7: the token guard

**Gotcha 6.** The blog's `PIIMiddleware` pattern only catches classic `ghp_` tokens. The fine-grained token from "Before you start" starts with `github_pat_` and isn't caught. The fixed pattern is in [section 4 of the lesson](README.md#4-the-token-guardrail-lesson).

## Clean up

- Stop `mda dev` with `Ctrl+C`.
- Delete or expire the fine-grained GitHub token when you no longer need it.
- In the Claude Console, check what the run cost and lower the spend limit again.
