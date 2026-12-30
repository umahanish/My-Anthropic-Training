# Claude Code Cheat Sheet (December 2026)

## Start and resume
```bash
claude                               # start in the current folder
claude --permission-mode manual      # ask before every edit and command
claude --permission-mode plan        # read-only until you approve a plan
claude --continue                    # resume the latest session here
claude --resume <name>               # resume a named session (/rename names it)
claude -p "explain report.py"        # one answer, no interactive session (scripts, CI); uses your Pro login
claude auth status                   # how you're signed in (Claude account or API key?)
claude setup-token                   # token for GitHub Actions on your Pro plan
claude doctor                        # check the install and settings files
```

## On a Pro plan
- `/model sonnet` for everyday labs; `/model opus` when you need deeper reasoning.
- `/usage` shows your five-hour and weekly allowance. `/clear` between tasks saves it.
- Keep `ANTHROPIC_API_KEY` **unset**, or Claude Code bills the API instead of your plan.
- Not on Pro: managed Code Review, server-managed settings, analytics (Team and Enterprise). Details: [PRO_PLAN.md](PRO_PLAN.md).

## Keys
| Key | Does |
|---|---|
| `Shift+Tab` | Cycle permission modes: manual, acceptEdits, plan, then auto where available |
| `Esc` | Stop Claude mid-turn so you can redirect it |
| `Esc` `Esc` | On an empty prompt: rewind (same as `/rewind`) |
| `Ctrl+G` | Open the prompt, or a plan, in your editor |
| `Ctrl+O` | Transcript: every tool call in detail |
| `!command` | Run a shell command yourself; Claude sees the output |
| `@file` | Point Claude at a file |

## Commands you'll use daily
| Command | Does |
|---|---|
| `/init` | Write a starter CLAUDE.md for this project |
| `/memory` | Edit CLAUDE.md and other memory files |
| `/context` (`/context all`) | What is using the context window (and which memory files and rules are loaded) |
| `/compact [focus]` | Summarise the conversation to free context |
| `/clear` | Start fresh: new task, empty context |
| `/rewind` | Undo Claude's file edits and/or the conversation to an earlier prompt |
| `/plan [task]` | Plan first, in plan mode |
| `/diff` | See what changed |
| `/code-review [high] [--fix]` | Fresh reviewer checks the diff for bugs (`/review` is the same) |
| `/security-review` | Look for security problems in your branch's changes (needs an `origin` remote) |
| `/skills`, `/hooks`, `/mcp`, `/permissions` | See what's loaded |
| `/status` | Account, model and version |
| `/usage` | How much of your plan's allowance you've used |
| `/model [sonnet\|opus\|haiku]` | Switch model (saved for next time) |

## Permission modes
| Mode | Claude asks before | Use for |
|---|---|---|
| `plan` | It can't change anything until you approve | Unfamiliar code, big changes |
| `manual` (`default`) | Every edit and command | Learning, sensitive repos |
| `acceptEdits` | Most commands (edits and simple file commands like `mkdir` go ahead) | Trusted refactors you'll review with `/diff` |
| `auto` | Nothing; a safety check approves or blocks | Everyday work, where available |
| `dontAsk` | Nothing; anything not pre-allowed is refused | Scripts and CI |
| `bypassPermissions` | Nothing at all | Throwaway containers only |

Deny rules in `settings.json` block in **every** mode.

## What goes where
| You want | Put it in | Loaded |
|---|---|---|
| Facts and conventions for every session | `CLAUDE.md` (under 200 lines) | Session start |
| Rules for some files only | `.claude/rules/x.md` with `paths:` | When Claude touches a match |
| A procedure or know-how | `.claude/skills/x/SKILL.md` | When relevant, or `/x` |
| A command only you start | Skill with `disable-model-invocation: true` and `$ARGUMENTS` | When you type `/x` |
| A specialist with its own context | `.claude/agents/x.md` (`name`, `description`, `tools`, `model`) | When delegated |
| Tools from another system | `.mcp.json` (`claude mcp add --scope project ...`) | Session start, after approval |
| Something that **must** happen or never happen | Hook or permission rule in `.claude/settings.json` | Always: enforced |

## A hook that blocks an edit
```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Edit|Write",
        "hooks": [ { "type": "command", "command": "python",
                     "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/protect_tests.py"] } ] }
    ]
  },
  "permissions": { "deny": ["Bash(git push *)", "PowerShell(git push *)", "Read(./.env)"] }
}
```
The script reads JSON on stdin (`tool_input.file_path`). Exit `0` allows; exit `2` blocks and sends stderr to Claude. Normalise `\` to `/` for Windows paths. On Windows without Git Bash, Claude Code runs commands through PowerShell, so give every `Bash(...)` rule a `PowerShell(...)` twin. Rules apply in the order deny, ask, allow.

## The workflow
**Explore** (plan mode, read only) → **Plan** (edit it with `Ctrl+G`) → **Implement** (tests prove it) → **Commit**. For bigger features: interview into `SPEC.md`, `/clear`, tests first, subagent review against the spec.

## Habits that pay off
- Give Claude a way to check itself: a test, a command, expected output.
- `/clear` between unrelated tasks. Use subagents for big searches.
- Advisory (CLAUDE.md, rules) asks. Enforced (hooks, deny rules, branch protection) stops.
- Review the diff before you commit. Claude's work is a draft until you've read it.
