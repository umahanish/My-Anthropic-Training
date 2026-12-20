# Lab 7.4b: Fix a bug with a Sonnet lead, an Opus reviewer and a Haiku team

**Time:** 30 minutes · **Plan:** Pro or higher · **Needs:** Claude Code signed in, Python 3.10+, Git

> **You'll build:** four subagents in `.claude/agents/` and use them to fix the bug in a fresh copy of the Module 7 lab project.
> **Done when:** `python check_agents.py --path ~/routing-lab` prints `RESULT: PASS`.

Read the lesson first: [`README.md`](README.md).

| Step | What you do | Time |
|---|---|---|
| 1 | Make a fresh lab project | 3 min |
| 2 | Add the four subagents | 7 min |
| 3 | Start the lead on Sonnet and note your usage | 2 min |
| 4 | Fix the bug with the team | 12 min |
| 5 | Compare and check | 6 min |
| 6 | Stretch: `opusplan` | optional |

On Windows use `py` where this page says `python`. On macOS, `python3` if `python` isn't found.

---

## Step 1: Make a fresh lab project *(3 min)*

From the `Training/Claude-code` folder of this repository:

```bash
python setup_lab.py --dest ~/routing-lab
cd ~/routing-lab
python -m pip install -r requirements.txt
python -m pytest -q
```

On Windows PowerShell use `--dest $HOME\routing-lab` and `cd $HOME\routing-lab`.

**Expected:** `1 failed, 4 passed`. That failing test is the bug you'll fix. A fresh copy means it doesn't matter whether you fixed it in Lab 1.

## Step 2: Add the four subagents *(7 min)*

You'll copy three ready-made subagents and write the fourth yourself.

1. Copy the three Haiku subagents. Replace `REPO` with where you cloned this repository.

   macOS or Linux:
   ```bash
   mkdir -p .claude/agents
   cp REPO/Training/Claude-code/Subagent-Model-Routing/agents/{repo-mapper,call-site-finder,test-auditor}.md .claude/agents/
   ```

   Windows PowerShell:
   ```powershell
   New-Item -ItemType Directory -Force .claude\agents
   "repo-mapper","call-site-finder","test-auditor" | ForEach-Object { Copy-Item "REPO\Training\Claude-code\Subagent-Model-Routing\agents\$_.md" .claude\agents\ }
   ```

2. Open `.claude/agents/test-auditor.md` and find `isolation: worktree`. That line gives the auditor its own clean copy of the repo.

3. Now write the reviewer yourself. Create `.claude/agents/plan-reviewer.md` with:
   - `name: plan-reviewer`
   - a `description` that says **when** to use it: before a plan, on a repeated error, before done
   - `tools: Read, Grep, Glob` (no `Edit`, `Write` or `Bash`: it advises, it never writes code)
   - `model: opus` and `effort: high`
   - a short body: what to say about a plan, a repeated error and finished work, in under 12 lines

   Stuck? Ask Claude Code to write it from that list, or compare with [`agents/plan-reviewer.md`](agents/plan-reviewer.md).

✅ **Checkpoint:** from `Training/Claude-code/Subagent-Model-Routing`, run `python check_agents.py --path ~/routing-lab --agents-only`. Fix anything it lists.

## Step 3: Start the lead on Sonnet and note your usage *(2 min)*

```bash
cd ~/routing-lab
claude --model sonnet --effort high
```

In Claude Code:

1. Type `/model`. **Expected:** Sonnet is selected. Press `Esc`.
2. Type `/usage` and write down the figures it shows. You'll compare at the end.

Start `claude` again if it was already running before you added the files: new subagents are picked up at start.

## Step 4: Fix the bug with the team *(12 min)*

Paste this prompt:

```text
Fix the failing test in this project. Work like this:
1. Use repo-mapper and call-site-finder in parallel: map the files that
   matter for days_until, and find every call site of days_until.
2. Write a short plan, then ask plan-reviewer to review it. Don't edit
   anything before the review.
3. Make the fix and run python -m pytest -q.
4. Commit the fix with a clear message.
5. Ask test-auditor to run the tests in its clean worktree.
6. Ask plan-reviewer to check the finished work before you tell me it's done.
```

Approve the edit, the test run and the commit when Claude Code asks.

**What you should see:**

| Stage | In the transcript |
|---|---|
| Search | Rows for `repo-mapper` and `call-site-finder`, running at the same time |
| Plan | A short plan, then a row for `plan-reviewer` with its advice |
| Build | One edit in `contract_alerts.py`: `.days - 1` becomes `.days`. Then `5 passed` |
| Audit | A row for `test-auditor` reporting `5 passed` and the commit it tested |
| Finish | `plan-reviewer` says the work is ready |

Press `Ctrl+O` to open the full transcript and see what each subagent did.

## Step 5: Compare and check *(6 min)*

1. Type `/usage` again and compare with Step 3.
2. Type `/context`. The files the subagents read aren't in the lead's context, only their summaries.
3. Exit Claude Code and run the checker:

   ```bash
   python check_agents.py --path ~/routing-lab
   ```

   **Expected:** `RESULT: PASS`.

4. Fill in this table in your notes:

   | Who | Model | What it did | How many times |
   |---|---|---|---|
   | Lead | Sonnet | | |
   | repo-mapper | Haiku | | |
   | call-site-finder | Haiku | | |
   | test-auditor | Haiku | | |
   | plan-reviewer | Opus | | |

**Discuss:** where would running everything on Opus have given a better result? Where would it only have used more of your limit?

## Step 6 (Stretch): Plan with Opus, build with Sonnet *(optional, 8 min)*

`opusplan` gives you the reviewer idea with no subagent: Opus while you're in plan mode, Sonnet when it builds.

1. In `~/routing-lab`, start `claude` and type `/model opusplan`.
2. Press `Shift+Tab` until you see plan mode, then ask: `Plan a test for a contract that ends today.`
3. Accept the plan. Claude Code switches to Sonnet to write the test.

Compare: the reviewer subagent checks the plan **and** the finished work; `opusplan` only plans with Opus.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| "No such agent" or the subagent isn't used | Exit and start `claude` again. Check the file is in `.claude/agents/` and ends in `.md`. |
| The auditor still sees the failing test | A worktree starts from your committed code, not your unsaved changes. Make sure step 4 of the prompt committed the fix. |
| You hit your usage limit | Wait for the reset that `/usage` shows. Haiku subagents with `effort: low` use the least. |
| The lead edits before the review | Say: `Stop. Ask plan-reviewer first.` A prompt is advice, not a rule; Lab 6 shows how hooks enforce things. |
| `ANTHROPIC_API_KEY` is set in your shell | Unset it for this lab. With it set, Claude Code bills the API instead of your Pro plan. |

## What you learned

- One task, three model sizes: Haiku reads, Sonnet builds, Opus judges.
- A model and an effort level can be set per subagent in its front matter.
- Read-only tools turn a subagent into an advisor that can't write code.
- `isolation: worktree` gives a subagent a clean copy of your committed code.
