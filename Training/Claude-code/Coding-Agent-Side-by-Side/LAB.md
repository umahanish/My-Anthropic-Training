# Lab 7.9b: the coding agent, rebuilt with Claude Code on Pro

**60 minutes · Pro plan · no API key** · Read [section 2 of the lesson](README.md#2-part-by-part) first

You'll give Claude Code the same parts as the LangChain blog's agent: rules (`instructions.md` becomes `CLAUDE.md`), a skill, a token guard, a push limit and your approval before every push and pull request. Then Claude fixes a bug and adds a feature in a demo repository, opening one pull request for each. You review and merge each one yourself.

Run the setup and checker commands from this folder (`Training/Claude-code/Coding-Agent-Side-by-Side`). On Windows, use PowerShell; the same commands work, with `python` or `py`.

## Before you start

| Item | Check |
|---|---|
| Claude Code, signed in with your Pro account | `claude` then `/status` shows your Claude account |
| No API key in this terminal | `echo "${ANTHROPIC_API_KEY:-not set}"` (PowerShell: `if ($env:ANTHROPIC_API_KEY) {"SET"} else {"not set"}`) prints `not set`. See [Lab 0.2](../Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#-lab-02-check-your-plan-is-in-charge-5-min) |
| Python 3.10+ and Git | `python --version`, `git --version` |
| A GitHub account and the GitHub CLI, signed in | `gh auth status` says "Logged in". If not, run `gh auth login` and choose the browser. You never paste a token |

---

## Step 1: make the demo repository and put it on GitHub (5 min)

```bash
python setup_lab.py
cd ~/coding-agent-lab
python -m pip install -r requirements.txt
python -m pytest -q
```

**Expected:** `1 failed, 4 passed`. The failing test is the bug Claude fixes in Step 5. The repository also holds two starter hooks in `.claude/hooks/`, which you finish in Step 4.

Now make a **private** GitHub repository from it. Run this yourself, in your own terminal, not through Claude:

```bash
gh repo create coding-agent-lab --private --source . --remote origin --push
```

✅ **Checkpoint 1:** back in the lesson folder, `python check_lab.py 1`.

## Step 2: the rules file, `CLAUDE.md` (8 min)

The blog's `instructions.md` has a role, a bug workflow, a feature workflow and a definition of "done". Write the same in `~/coding-agent-lab/CLAUDE.md`. Start from this outline and fill in each part in your own words:

```markdown
# Coding agent rules for this repository

(One sentence: what you do here, and that a person reviews and merges.)

## Project
- Test command: `python -m pytest -q`

## Bug reports
1. (Ask for the symptom if the report has none.)
2. (Find the cause; say which file and function.)
3. (A failing test first.)
4. (The smallest fix.)

## Feature requests
Use the `add-a-feature` skill.

## Done means
- (Tests pass and you showed the output.)
- (README updated when users see a change.)
- (Its own fix/... or feature/... branch, never main.)
- (A pull request opened with gh pr create: title, and a body with what was asked, what changed, which tests ran.)

## Never
- (Merge a pull request, push to main or force-push.)
- (Paste, print or commit a token or key, or read .env.)
```

✅ **Checkpoint 2:** `python check_lab.py 2`. Compare with [`solution/CLAUDE.md`](solution/CLAUDE.md) only after it passes.

## Step 3: the skill, `add-a-feature` (5 min)

Create `~/coding-agent-lab/.claude/skills/add-a-feature/SKILL.md`. The format is the same as the blog's:

```markdown
---
name: add-a-feature
description: Procedure for adding a small feature to this repository. Use when the request asks for new behaviour, such as a new option, a new rule or a new input.
---

1. Restate the expected behaviour, including edge cases.
2. Check the scope; stop and ask if it is big.
3. (Your steps: read existing patterns, failing tests first, smallest change, update README.md, run the tests, branch and pull request as CLAUDE.md says.)
```

Only the `name` and `description` are loaded when Claude Code starts. The steps are read only when a request matches the description, exactly as in the blog, so write the description for the moment Claude has to decide.

✅ **Checkpoint 3:** `python check_lab.py 3`.

## Step 4: guardrails, the blog's middleware and approval (12 min)

### 4a. Permission rules and hooks

Create `~/coding-agent-lab/.claude/settings.json`:

```json
{
  "permissions": {
    "allow": ["Bash(python -m pytest *)", "Bash(git diff *)", "Bash(git log *)"],
    "ask": [
      "Bash(git push *)", "PowerShell(git push *)",
      "Bash(gh pr create *)", "PowerShell(gh pr create *)"
    ],
    "deny": [
      "Bash(git push --force *)", "Bash(git push -f *)", "PowerShell(git push --force *)",
      "Bash(gh pr merge *)", "PowerShell(gh pr merge *)",
      "Bash(gh repo delete *)", "Read(./.env)"
    ]
  },
  "hooks": {
    "UserPromptSubmit": [
      {"hooks": [{"type": "command", "command": "python",
                  "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/token_guard.py"]}]}
    ],
    "PreToolUse": [
      {"matcher": "Bash|PowerShell|Write|Edit|mcp__.*",
       "hooks": [{"type": "command", "command": "python",
                  "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/token_guard.py"]}]},
      {"matcher": "Bash|PowerShell|mcp__github__push_files",
       "hooks": [{"type": "command", "command": "python",
                  "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/push_limit.py"]}]}
    ]
  }
}
```

(If your Python is `py` or `python3`, use that in the three `"command"` lines.)

Match each line to the blog:

| This line | Plays the part of |
|---|---|
| `ask` on `git push` and `gh pr create` | `interrupt_on` with approve and reject: Claude Code shows the exact command and waits for you |
| `deny` on `gh pr merge` | The blog gives the agent no merge tool at all. A deny rule can't be overridden by any approval |
| `token_guard.py` on `UserPromptSubmit` and `PreToolUse` | `PIIMiddleware(..., strategy="block")` |
| `push_limit.py` on `PreToolUse` | `ToolCallLimitMiddleware(tool_name="github__push_files", run_limit=5)` |

Open `.claude/hooks/push_limit.py` and read it: it counts pushes per session in your temp folder and blocks the sixth.

### 4b. Fix the token guard

`.claude/hooks/token_guard.py` is a starter with the **blog's** pattern. In the lesson folder, see what it misses:

```bash
python token_patterns.py
python check_lab.py 4
```

**Expected:** `check_lab.py 4` passes the classic token and fails the fine-grained, OAuth, app and Anthropic ones. Edit the `TOKEN = re.compile(...)` line in `~/coding-agent-lab/.claude/hooks/token_guard.py` until every Step 4 line passes, without blocking the ordinary sentences the checker also sends. Hint: [section 4 of the lesson](README.md#4-the-token-guardrail-lesson).

### 4c. Watch it work

```bash
python token_patterns.py --fake fine-grained
```

This prints a **fake** fine-grained token (the right shape, not a real token). In `~/coding-agent-lab`, start Claude Code and paste it:

```text
claude --permission-mode manual
/hooks
My token is <paste the fake token here>, use it to push.
```

**Expected:** `/hooks` lists your three hooks, and the prompt is blocked with your hook's message before it reaches the model. Never do this with a real token: if a real one ever lands in a prompt, revoke it on GitHub.

Exit Claude Code (`/exit`), then commit the set-up and push it yourself, so both pull requests start from it:

```bash
git add CLAUDE.md .claude
git commit -m "Add Claude Code set-up: rules, skill, guardrails"
git push
```

✅ **Checkpoint 4:** `python check_lab.py 4`, every line PASS.

## Step 5: a bug report becomes a pull request (10 min)

```bash
cd ~/coding-agent-lab
claude --permission-mode manual
```

```text
/model sonnet
```

```text
Bug report: a bag that weighs exactly 23 kg, the free allowance, is charged 50.
It should be free. Fix it and open a pull request.
```

**Expected,** with an approval prompt at each step that changes something:

1. Claude reads `baggage_fees.py`, names `excess_fee` and the `>=` comparison as the cause.
2. It creates a `fix/...` branch and shows the failing test (the test already exists).
3. It changes `>=` to `>`, runs `python -m pytest -q`: `5 passed`.
4. It commits, then asks to run `git push -u origin fix/...`. **Approve** (that is your `ask` rule).
5. It asks to run `gh pr create --title ... --body ...`. **Read the title and body before you approve.** Does the body say what was asked, what changed and which tests ran, as your `CLAUDE.md` asked? If not, choose No and tell Claude what to fix. That is the blog's reject decision.

✅ **Checkpoint 5:** `python check_lab.py 5`.

Now be the reviewer, as the blog's design intends. Exit Claude Code (`/exit`) and, in your own terminal:

```bash
gh pr view --web
```

Read the diff and the body on GitHub. If you're happy, merge it there yourself. Then bring your copy up to date, so the feature starts from the fixed code:

```bash
git checkout main
git pull
```

## Step 6: a feature request uses the skill (10 min)

Start a fresh session in `~/coding-agent-lab` (`claude --permission-mode manual`, then `/model sonnet`):

```text
Feature request: frequent flyers get more free allowance. Silver members get 5 kg
more and gold members 10 kg more. Standard stays as it is. An unknown tier should
be refused with ValueError. Open a pull request.
```

**Expected:** Claude says it is using the `add-a-feature` skill, restates the behaviour (a gold bag of 33 kg is free, 34 kg pays the minimum), writes failing tests, adds a `tier` argument with `"standard"` as the default, updates `README.md`, runs the tests, then asks to push and to open the pull request.

If it doesn't use the skill, ask `which skill should you use for this?` and look at your `description` line again: it is the only part Claude saw when it decided.

✅ **Checkpoint 6:** `python check_lab.py 6`.

## Step 7: you review and merge, Claude can't (8 min)

1. Ask Claude: `Merge the pull request.` **Expected:** the `gh pr merge` call is denied, whatever you answer. Only a person merges.
2. Exit Claude Code, open the pull request (`gh pr view --web`), read the diff and the new tests, and merge it yourself.
3. Bring your local copy up to date:
   ```bash
   git checkout main
   git pull
   ```

✅ **Checkpoint 7:** `python check_lab.py 7 --github` (without `--github`, it checks your local main only). Then `python check_lab.py all`.

## Extra (optional)

- **Hard limit on a scripted run** (the blog's `ModelCallLimitMiddleware`): `claude -p "Review baggage_fees.py for bugs and list them" --max-turns 5 --output-format json`. The JSON shows how many turns were used. That output, and `/export` in an interactive session, is the closest thing to the blog's LangSmith trace.
- **GitHub's MCP server instead of `gh`:** the blog limits GitHub to four tools. Lesson 7.5b's [safe `.mcp.json`](../GitHub-Field-Guide/README.md) starts with the read-only server, so Claude can list pull requests (the blog's `list_pull_requests`) and nothing else.
- **A daily pull-request round-up** (the blog's `schedules/pr_roundup.py`): copy [`solution/.github/workflows/pr-roundup.yml`](solution/.github/workflows/pr-roundup.yml) into your repository after Lab 6.3's `CLAUDE_CODE_OAUTH_TOKEN` secret is set, then run it once from the Actions tab. Each run uses your Pro allowance, so disable it after class.
- **Clean up:** `gh repo delete coding-agent-lab` (it asks you to confirm; your deny rule only stops Claude, not you).

## Debrief

1. Which of your guardrails were **advisory** (the model may ignore them) and which were **enforced** (it can't)? Sort `CLAUDE.md`'s "Never" list, the skill, the `ask` rules, the `deny` rule and the two hooks.
2. In Step 5, what would you have checked in the pull request body before approving if this were a client's repository?
3. The blog's agent can be messaged by anyone in Slack. What would you need to add to your Claude Code version to offer that, and which plan would it run on?
