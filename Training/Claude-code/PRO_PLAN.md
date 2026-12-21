# Doing this module on a Claude Pro plan

**Short answer: a Claude Pro plan is enough for every lab in this module.** You sign in to Claude Code with the same account you use on claude.ai, and every topic from 7.1 to 7.9 works. This page tells you the few things that work differently on Pro, and how not to run out of usage halfway through the day.

Checked on 19 December 2026 against Anthropic's documentation (links at the bottom) and Claude Code 2.1.353.

## What works on Pro

| Topic | Feature | On Pro? |
|---|---|---|
| 7.1 | Claude Code in the terminal, VS Code and JetBrains | ✅ Yes |
| 7.2 | Plan mode, permission modes, auto mode, `/rewind` | ✅ Yes |
| 7.3 | CLAUDE.md, `/context`, `/compact`, `/code-review` | ✅ Yes |
| 7.4 | Subagents | ✅ Yes |
| 7.5 | Skills, plugins, MCP servers | ✅ Yes |
| 7.6 | Hooks | ✅ Yes |
| 7.6 | Scripting Claude Code with `claude -p` (headless mode) | ✅ Yes, uses your Pro login ([Lab 6.2 Path A](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#-lab-62-run-the-agent-loop-from-a-script-15-min)) |
| 7.6 | Python Agent SDK (`sdk_demo.py`) | ⚠️ Needs an API key and pay-as-you-go credit (Lab 6.2 Path B, optional) |
| 7.6 | GitHub Actions (`@claude` on a pull request) | ✅ Yes, with a token from `claude setup-token` ([Lab 6.3](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#-lab-63-stretch-github-actions-with-your-pro-plan-15-min)) |
| 7.7 | Custom `/commands`, context control | ✅ Yes |
| 7.8 | Rules, permission rules, hooks as guardrails | ✅ Yes |
| 7.9 | Spec, tests, review, commit, pull request | ✅ Yes |

## What Pro doesn't have (and what to use instead)

These need a **Team or Enterprise** plan. You don't need any of them for the labs; your trainer may show them on slides.

| Feature | What it does | On Pro, use instead |
|---|---|---|
| Code Review (managed) | Anthropic's app reviews every pull request automatically | `/code-review` in your terminal (Lab 3.2), or the review workflow in GitHub Actions |
| Server-managed settings | An admin pushes one `settings.json` to every developer | A project `.claude/settings.json` committed to the repo (Labs 6 and 8) |
| Analytics dashboard | Usage and adoption charts for a whole organisation | `/usage` for your own usage |
| SSO, Claude Approvals, PR Steward | Company sign-in and admin workflows | Not needed for this course |

## How not to run out of usage

Your Pro plan has a **usage limit that resets every five hours, plus a weekly limit**, and it's shared with claude.ai: chatting on claude.ai uses the same allowance. A six-hour class with many agent runs can reach the five-hour limit, so:

1. **Use Sonnet for the labs.** Claude Code starts on Opus 5.5, the most capable model, which also uses your allowance fastest. In Claude Code, type:
   ```text
   /model sonnet
   ```
   This is saved for new sessions too. Switch back with `/model opus` when you want deeper reasoning, for example for the Lab 9 plan.
2. **Check what's left** at any time with `/usage` (or `/status` for the account and model).
3. **`/clear` between labs.** A long conversation is re-read on every turn, so it costs more than a fresh one.
4. **Let subagents do big searches** (Lab 4): their file reads don't fill your main conversation.
5. **If you hit the limit:** the message shows when it resets. Pair up with a neighbour until then. Don't buy usage credits or switch to an API account unless your company asked you to.

## Keep your Pro plan in charge: no `ANTHROPIC_API_KEY`

If the environment variable `ANTHROPIC_API_KEY` is set, Claude Code uses that API key and **bills the API account instead of your Pro plan**. Check before class:

```bash
# macOS / Linux
echo "${ANTHROPIC_API_KEY:-not set}"      # should print: not set
unset ANTHROPIC_API_KEY                    # remove it for this terminal
```

```powershell
# Windows PowerShell
if ($env:ANTHROPIC_API_KEY) { "SET" } else { "not set" }     # should print: not set
Remove-Item Env:ANTHROPIC_API_KEY -ErrorAction SilentlyContinue
```

Then, in the shell, `claude auth status` shows how you're signed in. If Claude Code keeps offering API credits, run `claude auth logout`, then `claude auth login` with your Pro account.

## If Claude Code won't install on your laptop

Corporate laptops sometimes block the installer. Pro also includes **Claude Code on the web** at [claude.ai/code](https://claude.ai/code), which runs in Anthropic's cloud on a GitHub repository. Push a copy of the lab project to your own GitHub account and you can follow most labs there. Hooks, MCP servers and plan mode work best in the terminal, so treat the web as a fallback, not the main path.

## Sources

- [Feature availability by plan](https://code.claude.com/docs/en/feature-availability) (code.claude.com)
- [Model configuration](https://code.claude.com/docs/en/model-config): default model on Pro is Opus 5.5
- [Run Claude Code programmatically](https://code.claude.com/docs/en/headless): `claude -p`
- [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview): the SDK authenticates with an API key
- [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions): `CLAUDE_CODE_OAUTH_TOKEN` works on Pro
- [Using Claude Code with your Pro or Max plan](https://support.claude.com/en/articles/11145838) (help centre): five-hour and weekly limits, the API key warning

Plans and limits change. Your trainer re-checks these pages before each class.
