# Lab 7.5b: vet before you install

**40 minutes · offline · no API key · no Node.js needed** · Works the same on a Pro plan

You'll review four sample repositories with a scanner, fix one so it passes, fill in a vetting card for a real repository by reading it (not installing it), and turn a set-up copied from READMEs into a safe, reviewable one.

The four samples in `lab/samples/` are **fictional** and written for this course. Nothing in them is ever run: `vet_repo.py` only reads text. Don't start Claude Code inside those folders: two of them hold deliberately unsafe settings.

Run every command from this folder (`Training/Claude-code/GitHub-Field-Guide`). On Windows, use PowerShell and `python` (or `py`) the same way.

---

## Step 1: scan four samples (10 min)

```bash
python vet_repo.py lab/samples/tone-polish
python vet_repo.py lab/samples/docs-helper
python vet_repo.py lab/samples/ship-fast-kit
python vet_repo.py lab/samples/repo-buddy
```

**Expected:** `tone-polish: PASS`, `docs-helper: REVIEW`, `ship-fast-kit: FAIL`, `repo-buddy: FAIL`.

For each FAIL line, open the file it names and find the exact line. Write down, in one sentence each:

1. What would `ship-fast-kit`'s install command do to your machine, and to **every** project you open afterwards?
2. Why is `repo-buddy` dangerous even though it has a licence and a remove section?
3. `tone-polish` passed. Name one check on the vetting card the scanner did **not** do for you.

> **Checkpoint 1:** you have the four verdicts and three sentences. Compare with a neighbour.

## Step 2: fix `docs-helper` (5 min)

`docs-helper` is a reasonable tool with two fixable problems. Make your own copy, then fix the copy:

```bash
python -c "import shutil; shutil.copytree('lab/samples/docs-helper', 'my-docs-helper')"
```

In `my-docs-helper/.mcp.json`:

1. Replace `docs-helper-mcp@latest` with the version you "reviewed": `docs-helper-mcp@2.3.1`.
2. The README's vendor note says the server honours `DO_NOT_TRACK`. Add `"DO_NOT_TRACK": "1"` to the server's `env` block.

```bash
python vet_repo.py my-docs-helper
```

**Expected:** `my-docs-helper: PASS`. Delete `my-docs-helper` when you're done.

> **Checkpoint 2:** a pass after two small edits. Discuss: was the original *unsafe*, or just *not yet reviewed*? That's the difference between FAIL and REVIEW.

## Step 3: vet one real repository by reading it (10 min)

Pick one **Keep** repository from [`VERDICTS.md`](VERDICTS.md). Open its GitHub page in your browser. Do **not** install it.

Fill in a copy of [`VETTING_CARD.md`](VETTING_CARD.md) for it, using only what the GitHub page, README and files show. For gstack, open its `setup` file; for an MCP server, find its read-only or isolated options.

> **Checkpoint 3:** a filled card with a decision and the remove command. Pairs who picked the same repository compare decisions; if they differ, find the row that caused it.

## Step 4: make a copied set-up safe (15 min)

Most people install MCP servers by pasting the line from each README. Make a project that starts that way:

```bash
python check_config.py --init ~/field-guide-lab
python check_config.py --path ~/field-guide-lab
```

**Expected:** 9 FAIL lines. The starter `.mcp.json` has Context7, GitHub and Playwright exactly as their READMEs suggest, with keys pasted in; `.claude/settings.json` allows every Bash command.

Edit the two files in `~/field-guide-lab` until every line passes:

| Fix | Where | Hint |
|---|---|---|
| Pin both npm packages | `.mcp.json` | `@upstash/context7-mcp@4.9.20`, `@playwright/mcp@0.0.88` (the versions checked for this lesson) |
| No profile on disk for the test browser | `playwright` args | add `--isolated` |
| GitHub in read-only mode | `github` url | `https://api.githubcopilot.com/mcp/readonly` |
| Secrets from the environment | `github` header, `context7` key | `"Bearer ${GITHUB_PAT}"`, `"${CONTEXT7_API_KEY}"` |
| No blanket allow | `.claude/settings.json` | remove `Bash(*)`; allow only what you need, like `Bash(python -m pytest:*)` |
| Deny what you never want | `.claude/settings.json` | `"deny": ["Read(./.env)", "mcp__playwright__browser_file_upload"]` |

On Windows, Claude Code starts `npx` servers through `cmd /c`: write `"command": "cmd", "args": ["/c", "npx", "-y", ...]`. The checker accepts both forms.

```bash
python check_config.py --path ~/field-guide-lab
```

**Expected:** `All checks pass: a safe, reviewable set-up.` Compare with [`solution/`](solution/).

> **Checkpoint 4:** all PASS. These two files are now safe to commit: a reviewer can see every server, every version and every rule, and no secret is in Git.

### Extra (optional, needs Node.js and the keys)

Copy your two files into the lab project from Module 7 (`~/claude-code-lab`), set `GITHUB_PAT` (a fine-grained token with read access to one repository) and `CONTEXT7_API_KEY` in your shell, start `claude`, and run `/mcp`. Claude Code asks you to approve each project server the first time. Ask: "Use context7 to look up how pytest fixtures work, then list the open issues in my repository." Then try to make it comment on an issue: the read-only server has no tool for it.

## Step 5: debrief (as a group)

| Question | Your answer |
|---|---|
| Which red flags did the scanner find that a busy person would miss? | |
| Which card rows can only a person check? | |
| What would you put in your team's approved list today, and at what scope? | |
| If a client asked "can we let every developer install skills from GitHub?", what would you answer? | |
