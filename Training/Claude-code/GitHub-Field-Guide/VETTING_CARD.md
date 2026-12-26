# Vetting card: a GitHub repository for Claude Code

**Goal:** decide whether your team should install a skill, plugin, MCP server or CLI from GitHub, before anyone runs it.
**Time:** 5 to 10 minutes per repository. Read; don't install.
**Use with:** Module 9's [skill review checklist](../../Enterprise%20Integration%20%26%20Deployment/Workshop_Handouts.md#handout-94-skill-review-checklist) for each skill inside the repository.

Repository: ______________________  Found via: ______________________  Date checked: __________

Kind (tick): ☐ Skill  ☐ Plugin  ☐ MCP server  ☐ CLI

## Part 1: the repository

| # | Check | Yes / No | Notes |
|---|---|---|---|
| 1 | It is the official repository for the product, or the owner is a person or company I can identify | | |
| 2 | It has a licence file, and the licence fits how we'll use it | | |
| 3 | It was changed in the last few months, and it isn't archived or marked "moved" | | |
| 4 | The README says clearly what it does and how to remove it | | |

## Part 2: the install

| # | Check | Yes / No | Notes |
|---|---|---|---|
| 5 | I read every install step. No `curl ... \| sh`, no script I haven't opened | | |
| 6 | It installs into the project (`.claude/`, `.mcp.json`), not user-wide, or I know why user-wide is needed | | |
| 7 | It adds no hooks, or I read each hook and know when it runs | | |
| 8 | I can pin a version (an npm version, a tag, a commit), not `@latest` | | |

## Part 3: access and data

| # | Check | Yes / No | Notes |
|---|---|---|---|
| 9 | Tokens and keys come from environment variables, never from a file in Git | | |
| 10 | It can run with the least access the task needs (read-only, one repository, an isolated browser) | | |
| 11 | I know what data leaves my machine, and telemetry can be turned off | | |
| 12 | Each skill inside passes the Module 9 checklist | | |

**Decision:** ☐ Install (project scope, pinned)  ☐ Try in a sandbox first  ☐ Reject

**Reason, in one sentence:** ____________________________________________

**Remove command, written before installing:** ____________________________

---

### How to score it

- **Any "No" in 5, 7 or 9:** reject, or try it only in a throwaway container or user account.
- **"No" in 1 or 2:** reject for company use, whatever the stars say.
- **"No" in 3, 6, 8, 10 or 11:** install only with a written reason and a fix (pin it, scope it, turn telemetry off).
- **All "Yes":** install at project scope, pinned, and add it to your team's approved list with today's date.
