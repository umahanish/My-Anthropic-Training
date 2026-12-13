# Claude Code & Developer Toolchains: Student Lab Guide
### Module 7: From First Prompt to Production Workflows (updated December 2026)

**Before you start:** read [Part A, the concepts page](00_Start_Here_Claude_Code_Concepts.md) (30 minutes). It has the pictures this guide refers to.

**How the labs work:** every lab runs in *your own copy* of a small IT project, `claude-code-lab`: a contract register with one deliberate bug. You never edit this repository. After each lab, one command tells you whether it worked and, if not, what to do:

```bash
python check_lab.py 3        # checks Lab 3; "all" checks every lab
```

**Legend:** 🟢 Core (everyone) · 🔵 Stretch (fast finishers) · ✅ Checkpoint · 🧯 If it goes wrong

Checked against Claude Code 2.1.346 and the documentation at code.claude.com in December 2026. Menus and wording change often: if a screen looks different, the idea is the same.

| Lab | Topic | You will create | Time |
|---|---|---|---|
| 0 | Set up the lab project | `~/claude-code-lab` | 10 min |
| 1 | Install, first prompt, undo | a fixed bug, then rewound | 25 min |
| 2 | Explore, plan, code, commit | a commit | 25 min |
| 3 | CLAUDE.md, context, code review | `CLAUDE.md` | 25 min |
| 4 | Subagents | `.claude/agents/code-reviewer.md` | 20 min |
| 5 | Skills and MCP servers | `.claude/skills/contract-review/`, `.mcp.json` | 25 min |
| 6 | Hooks, Agent SDK, GitHub | `.claude/settings.json`, `.claude/hooks/` | 30 min |
| 7 | Your own `/command` | `.claude/skills/fix-bug/` | 25 min |
| 8 | Rules and enforced policy | `.claude/rules/testing.md`, a deny rule | 20 min |
| 9 | Project: spec, TDD, review | `SPEC.md`, new tests | 40 min |

---

## 0. Set up the lab project 🟢 *(10 min)*

You need **Python 3.10+** and **Git**. On Windows, install [Git for Windows](https://git-scm.com/downloads/win); it also gives Claude Code a Bash shell (without it, Claude Code uses PowerShell).

From this folder (`Training/Claude-code`):

```bash
python setup_lab.py
cd ~/claude-code-lab                 # Windows PowerShell: cd $HOME\claude-code-lab
python -m pip install -r requirements.txt
python -m pytest -q
```

**Expected:**
```text
FAILED tests/test_contract_alerts.py::test_days_until_basic - assert 9 == 10
1 failed, 4 passed
```

Now look at the effect of the bug:

```bash
python report.py --today 2026-08-01
```

```text
Contracts needing a renewal notice on 2026-08-01: 3
  Nimbus Cloud Services      ends 2026-08-31  (29 days)  owner: Priya Nair
  Orbit Service Desk         ends 2026-09-15  (44 days)  owner: Sam Okafor
  Helix Backup Co            ends 2026-10-01  (60 days)  owner: Dev Patel
```

Helix Backup ends 61 days away and has a 60-day notice window, so it shouldn't be on the list yet. The day counts are one short. Hold that thought.

🧯 `setup_lab.py` says the folder exists: use it as it is, or run `python setup_lab.py --force` for a clean copy. Want it elsewhere? `python setup_lab.py --dest D:\labs\cc`, then pass `--path D:\labs\cc` to `check_lab.py`.

---

## 1. What is Claude Code? Install, first prompt, undo

**Why:** Claude Code reads your files, runs commands and changes code itself. You set the goal, approve the risky steps, and check the evidence. It is a separate install from claude.ai and the Console. ([Concepts §1 and §2](00_Start_Here_Claude_Code_Concepts.md#1-chat-window-versus-coding-agent))

### 🟢 Lab 1.1: Install and log in *(10 min)*

1. Install one way:
   ```bash
   # macOS, Linux, WSL
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   ```powershell
   # Windows PowerShell
   irm https://claude.ai/install.ps1 | iex
   ```
   ```bat
   :: Windows CMD
   curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd
   ```
   Homebrew (`brew install --cask claude-code`) and WinGet (`winget install Anthropic.ClaudeCode`) also work, but don't update themselves.
2. Open a **new** terminal and run `claude --version`.
   **Expected:** a version number followed by `(Claude Code)`, for example `2.1.346 (Claude Code)`.
3. Run `claude` once, anywhere, and follow the browser login (a Claude Pro, Max, Team or Enterprise account, or a Console account). Type `/status` to see which account you're using, then `/exit`.

🧯 `claude: command not found` → open a new terminal; the installer adds a folder to your PATH. Corporate laptop blocks the script → ask IT for the WinGet or Homebrew package. `claude doctor` (in the shell, not inside Claude) checks the install.

### 🟢 Lab 1.2: Your first real prompt *(10 min)*

![Permission modes](images/permission-modes.svg)

1. Start Claude in **manual** mode so you see every approval:
   ```bash
   cd ~/claude-code-lab
   claude --permission-mode manual
   ```
   The status bar shows `⏸ manual mode on`. (Without the flag, recent versions start in **auto** mode where it's available, and a background safety check approves steps for you. That's fine for real work, but you'd miss what happens.)
2. Ask: `what does this project do?` Notice Claude finds and reads the files itself.
3. Ask: `why does report.py flag Helix Backup Co on 2026-08-01?` See whether it traces the problem to `days_until`.
4. Ask: `fix the bug and run the tests`. Claude asks before the edit and before the test command. Read each prompt, then choose **Yes**.

**Expected:** a diff that removes `- 1` from `days_until`, then test output ending in `5 passed`.

✅ **Checkpoint:** in a second terminal, `python check_lab.py 1` → `PASS  Lab 1 ...: all 5 tests pass`.

### 🟢 Lab 1.3: Undo with /rewind *(5 min)*

Claude Code keeps a checkpoint of every file edit it makes.

1. Type `/rewind` (or press `Esc` twice on an empty prompt).
2. Pick the prompt from step 4 of Lab 1.2, then **Restore code**.
3. Ask Claude to run `python -m pytest -q` again. **Expected:** `1 failed, 4 passed`. The bug is back, ready for Lab 2.
4. `/exit`.

🧯 Rewind only covers edits made with Claude's file tools. Anything changed by shell commands, or by you, needs Git to undo.

---

## 2. The Explore, Plan, Code, Commit workflow

**Why:** if Claude jumps straight to code, it can solve the wrong problem. Plan mode keeps it read-only until you approve a written plan. ([Concepts §5](00_Start_Here_Claude_Code_Concepts.md#5-the-workflow-that-avoids-solving-the-wrong-problem))

```mermaid
flowchart LR
    E["Explore<br/>plan mode"] --> P["Plan<br/>you edit it"] --> I["Implement"] --> T{"Tests pass?"}
    T -- no --> I
    T -- yes --> C["Commit"]
```

### 🟢 Lab 2.1: Run the full workflow *(20 min)*

1. Start `claude --permission-mode manual`, then press `Shift+Tab` until the status bar shows `⏸ plan mode on`. (Or start any prompt with `/plan`.)
2. **Explore:**
   ```text
   Read contract_alerts.py and tests/test_contract_alerts.py and explain
   why one test fails. Don't change anything yet.
   ```
3. **Plan:**
   ```text
   Propose a fix. What exact line changes, and could it affect the other
   tests or report.py?
   ```
   When the plan appears, press `Ctrl+G` to open it in your editor and add one line, for example *"Also run report.py --today 2026-08-01 and show the output."* Save and close.
4. **Implement:** choose **Yes, manually approve edits**. Approve the edit and the commands.
   **Expected:** `5 passed`, and the report now lists **2** contracts (Nimbus at 30 days, Orbit at 45 days).
5. **Commit:** `commit this with a descriptive message`.

✅ **Checkpoint:** `python check_lab.py 2` → `PASS ... 2 commits, latest: <your message>`.

🧯 `Shift+Tab` at the plan approval prompt *approves* the plan. Press `Esc` first if you want to leave plan mode without approving.

### 🔵 Lab 2.2 (Stretch): Iterate on a plan without building it *(8 min)*

1. `/plan add a --days option to report.py that lists every contract ending within N days`
2. At the approval prompt choose **No, keep planning** and push back: *"Show the exact CLI output format first."*
3. Was the second plan better? Press `Esc` and don't implement it: Lab 9 builds a similar feature properly.

---

## 3. CLAUDE.md, context and code review

**Why:** CLAUDE.md is project memory: Claude reads it at the start of every session, so you stop repeating yourself. Keep it under 200 lines; longer files cost context and are followed less reliably. ([Concepts §4](00_Start_Here_Claude_Code_Concepts.md#4-context-the-resource-you-manage))

### 🟢 Lab 3.1: Generate and refine a CLAUDE.md *(12 min)*

1. In the lab project, run `/init`. Claude studies the code and writes `CLAUDE.md`.
2. Open it. Does it name the test command (`python -m pytest -q`)? Add facts Claude couldn't have discovered:
   ```markdown
   ## Workflow
   - Always run `python -m pytest -q` after changing any .py file, and show the output.
   - A contract ending exactly notice_days away needs notice today.
   ```
3. Run `/context all` and find `CLAUDE.md` under **Memory files**. `/memory` opens it for editing later.

✅ **Checkpoint:** `python check_lab.py 3`.

### 🟢 Lab 3.2: Context, review and compaction *(12 min)*

1. Run `/context`. Note the percentage used.
2. Ask: `add type hints and a docstring to every function in report.py`. Approve.
3. Run `/diff` to see what changed, then `/code-review`. A fresh reviewer that hasn't seen your conversation checks just the diff for bugs. (`/review` is the same command; `/code-review high` looks harder; `--fix` applies the findings.)
4. Run `/compact Focus on the report.py changes`. Then `/context` again: usage drops, and CLAUDE.md is still listed because it's re-read from disk after compaction.
5. Commit the change, then `/clear` before the next lab: new task, clean context.

🧯 `/code-review` finds nothing? Good: a reviewer that always finds *something* is a reviewer you can't trust.

---

## 4. Subagents: specialists with their own context

**Why:** a subagent does the reading in **its own** context window and hands back only a summary, so your main conversation stays small. You can also lock it down, for example read-only.

```mermaid
sequenceDiagram
    actor You
    participant Main as Main conversation
    participant Rev as code-reviewer subagent
    You->>Main: "Use the code-reviewer subagent on contract_alerts.py"
    Main->>Rev: task + instructions
    Rev->>Rev: Read, Grep, git diff (own context)
    Rev-->>Main: short list of findings
    Main-->>You: findings (the file reads never entered your context)
```

### 🟢 Lab 4.1: Build a code-reviewer subagent *(12 min)*

1. Ask Claude to write it (the `/agents` command now just reminds you to do this; older versions opened a wizard):
   ```text
   Create a project-level code-reviewer subagent in .claude/agents/ that
   reviews code for wrong results, security problems and missing tests.
   Make it read-only (tools: Read, Grep, Glob, Bash) and use Sonnet.
   ```
2. Open `.claude/agents/code-reviewer.md`. The top should look like:
   ```markdown
   ---
   name: code-reviewer
   description: Reviews code changes for bugs, security problems and missing tests. Use after changing Python files.
   tools: Read, Grep, Glob, Bash
   model: sonnet
   ---
   ```
   The `description` is how Claude decides when to delegate, so make it say *when*.
3. Ask: `Use the code-reviewer subagent to review contract_alerts.py`. **Expected:** a row like `code-reviewer(Review contract_alerts.py)` in the transcript, then a short summary.

✅ **Checkpoint:** `python check_lab.py 4`.

🧯 "No such agent" → exit and restart `claude`; new agent files are picked up at start.

### 🔵 Lab 4.2 (Stretch): Parallel research *(8 min)*

1. Ask: `Use two subagents in parallel: one maps our test coverage, one reviews error handling in contracts.py.`
2. Press `Ctrl+O` to open the transcript and watch both run. Compare `/context` before and after: the files they read never landed in your context.

---

## 5. Skills and MCP servers

**Why:** a **skill** is a folder with a `SKILL.md`: know-how or a procedure that loads only when needed (Claude sees just its name and description until then). It's the same idea as the Skill you built in claude.ai in Module 3. An **MCP server** gives Claude tools from another system: the protocol you built a server for in Module 6.

### 🟢 Lab 5.1: A contract-review skill *(12 min)*

1. Create `.claude/skills/contract-review/SKILL.md` (paste your Module 3 skill if you have one, or this):
   ```markdown
   ---
   name: contract-review
   description: Review a vendor contract or the contract register for renewal risk. Use when asked about renewal dates, notice deadlines or which contracts need action.
   ---

   # Contract review
   Use data/contracts.csv and the helpers in contract_alerts.py.
   For each contract report: vendor, end date, days left, last day to give notice,
   status (Act now / Plan / OK) and the owner to contact.
   Work out dates with the code, not in your head: run python report.py --today YYYY-MM-DD.
   Flag contracts over 100,000 a year as high value.
   ```
2. Type `/skills`: `contract-review` is in the list. Then try it both ways:
   - `/contract-review which contracts need action on 2026-08-01?`
   - In a new prompt, without the slash: `Which vendor renewals should I worry about this quarter?` Did Claude pick the skill by itself?

### 🟢 Lab 5.2: Connect your Module 6 MCP server *(13 min)*

1. Use the Python that has FastMCP installed (your Module 6 venv) and the full path to `Training/MCP/contract_server.py`:
   ```bash
   claude mcp add --scope project contracts -- python /full/path/to/Training/MCP/contract_server.py
   ```
   Windows example: `claude mcp add --scope project contracts -- C:\course\.venv\Scripts\python.exe C:\course\Training\MCP\contract_server.py`

   **Expected:** `Added stdio MCP server contracts with command: ... to project config`. `--scope project` writes `.mcp.json` in the project so your team gets the same server.
2. `claude mcp list` **Expected:** `contracts: ... - ⏸ Pending approval (run claude to approve)`. Project servers need your approval once, because anyone can commit a `.mcp.json`.
3. Start `claude`, approve the server, and run `/mcp`. **Expected:** `contracts` connected, with tools such as `list_vendors` and `check_contract_status`.
4. Ask: `What's the renewal status of the Nimbus Cloud Services contract?` Approve the `mcp__contracts__check_contract_status` call.

✅ **Checkpoint:** `python check_lab.py 5`.

🧯 Server shows **failed** → run the exact command from `.mcp.json` in a terminal; usually it's the wrong Python (no FastMCP) or a relative path. `/mcp reconnect all` retries.

---

## 6. Hooks, the Agent SDK and GitHub

**Why:** a hook is a script **Claude Code** runs at a lifecycle point, such as just before a tool runs. It is enforced, unlike a CLAUDE.md line, which the model may or may not follow. ([Concepts §7](00_Start_Here_Claude_Code_Concepts.md#7-advisory-versus-enforced-the-most-important-idea-in-this-module))

![Advisory versus enforced controls](images/advisory-vs-enforced.svg)

| Exit code from a `PreToolUse` hook | What happens |
|---|---|
| `0` | The tool call goes ahead |
| `2` | The call is **blocked**; your stderr text is shown to Claude as the reason |
| anything else | A non-blocking error; the call goes ahead |

### 🟢 Lab 6.1: Block edits to the test file *(15 min)*

1. Save as `.claude/hooks/protect_tests.py` (Python works on Windows, macOS and Linux, and needs no `jq`):
   ```python
   import json
   import sys

   PROTECTED = "tests/test_contract_alerts.py"

   event = json.load(sys.stdin)
   file_path = event.get("tool_input", {}).get("file_path", "").replace("\\", "/")  # Windows paths use \

   if file_path.endswith(PROTECTED):
       print("Blocked: don't edit the test file. Fix the bug in contract_alerts.py instead.", file=sys.stderr)
       sys.exit(2)
   sys.exit(0)
   ```
2. Create `.claude/settings.json`:
   ```json
   {
     "hooks": {
       "PreToolUse": [
         {
           "matcher": "Edit|Write",
           "hooks": [
             {
               "type": "command",
               "command": "python",
               "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/protect_tests.py"]
             }
           ]
         }
       ]
     }
   }
   ```
   With `args`, Claude Code runs `python` directly with no shell, so spaces in the path are safe. (If your Python is `py` or `python3`, use that.)
3. Test the script **before** you trust it, by sending it a fake event:
   ```bash
   echo '{"tool_input":{"file_path":"tests/test_contract_alerts.py"}}' | python .claude/hooks/protect_tests.py; echo "exit $?"
   ```
   ```powershell
   '{"tool_input":{"file_path":"tests/test_contract_alerts.py"}}' | python .claude\hooks\protect_tests.py; "exit $LASTEXITCODE"
   ```
   **Expected:** the "Blocked" message and `exit 2`.
4. Run `claude doctor` in the shell. **Expected:** no "Invalid settings" section.
5. Start `claude`, run `/hooks` to see your hook listed, then ask: `change the expected value in test_days_until_basic to 9`. **Expected:** the edit is blocked and Claude shows your reason, then offers to fix `contract_alerts.py` instead.

✅ **Checkpoint:** `python check_lab.py 6`. It also feeds the hook a Windows-style path, so a hook that forgets the `\` fix fails here.

🧯 Hook never fires → check `/hooks`; restart `claude` after editing settings; `claude --debug` writes a log that shows each hook run.

### 🔵 Lab 6.2 (Stretch): The Agent SDK *(15 min)*

The [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) runs the same agent loop from your own Python.

1. `python -m pip install claude-agent-sdk` and set `ANTHROPIC_API_KEY` (the SDK doesn't read `.env` files).
2. Give it a fresh copy with the bug: `python setup_lab.py --dest ~/sdk-lab`
3. Dry run: `python sdk_demo.py --dry-run` shows the options without calling the API.
4. Real run: `python sdk_demo.py --lab ~/sdk-lab`. It is capped at 15 turns and US$0.50.
   **Expected:** text from Claude, `[tool] Read`, `[tool] Edit`, `[tool] Bash` lines, then `Done: success, turns=..., cost=$...`.
5. Read [`sdk_demo.py`](sdk_demo.py): `permission_mode="acceptEdits"` approves file edits that the CLI would ask about, and `allowed_tools` pre-approves the rest. Where would you use this at work?

### 🔵 Lab 6.3 (Stretch): GitHub Actions *(10 min, needs a GitHub repo you admin)*

1. Push a copy of the lab project to a github.com repository you own.
2. In Claude Code there, run `/install-github-app` and follow the prompts (it installs the Claude GitHub app, adds the API key secret and offers a workflow file).
3. Open a pull request and comment `@claude summarize this diff`. Claude replies on the PR.

---

## 7. Your own `/command`: skills you start by hand

**Why:** custom commands **are** skills. `disable-model-invocation: true` means only *you* can start it, by typing `/name`. `$ARGUMENTS` becomes whatever you type after the name. (Old `.claude/commands/*.md` files still work, but use skills for new work.)

### 🔵 Project: Build `/fix-bug` *(25 min)*

1. Create `.claude/skills/fix-bug/SKILL.md`:
   ```markdown
   ---
   name: fix-bug
   description: Fix a specific bug end to end, test first
   argument-hint: [what is wrong]
   disable-model-invocation: true
   ---

   Fix this bug: $ARGUMENTS

   1. Find the code that causes it. Say which file and function.
   2. Write a failing test that reproduces it, unless one exists. Run it and show it failing.
   3. Make the smallest change that fixes it.
   4. Run python -m pytest -q and show the output. Keep going until everything passes.
   5. Commit with a message that says what was wrong and how you fixed it.
   ```
2. Plant a bug for it to find. In `contracts.py`, change `notice_days=int(row["notice_days"]),` to `notice_days=int(row["annual_cost"]),` and run `python report.py --today 2026-08-01`: it now lists all six contracts.
3. Run: `/fix-bug report.py lists all six contracts on 2026-08-01, but only Nimbus and Orbit are inside their notice window`
   **Expected:** a new failing test, a one-line fix in `contracts.py`, `passed` output, and a commit.
4. **Context control:** run `/context`, then `/compact Focus on the bug fix, drop the exploration`, then `/context` again. What survived?

✅ **Checkpoint:** `python check_lab.py 7`.

---

## 8. Rules: guardrails, constraints and enforced policy

**Why:** `.claude/rules/` splits CLAUDE.md into topic files. A rule with `paths:` loads only when Claude touches a matching file. Rules and CLAUDE.md are both **advisory**. For a hard guarantee use a hook or a `permissions.deny` rule.

### 🟢 Lab 8.1: A path-scoped rule *(10 min)*

1. Create `.claude/rules/testing.md`:
   ```markdown
   ---
   paths:
     - "**/test_*.py"
   ---

   # Testing rules
   - Never weaken or delete an assertion to make a test pass. Fix the code instead.
   - Every test has a one-line docstring that says what it checks.
   - Use fixed dates in tests, never date.today().
   ```
   `**/` matters: the tests live in `tests/`, and a bare `test_*.py` pattern is relative to the project root.
2. `/clear`, then `/context all`: the rule is **not** listed yet.
3. Ask: `add a test for needs_renewal_notice one day outside the window`. Then `/context all` again: now it is, and the new test should have a docstring and a fixed date.

### 🟢 Lab 8.2: Advisory versus enforced *(10 min)*

1. Add to CLAUDE.md: `Never run git push.`
2. Add a deny rule to `.claude/settings.json`, next to `"hooks"`:
   ```json
   "permissions": {
     "deny": ["Bash(git push *)"]
   }
   ```
3. Restart `claude` and ask: `push this branch to origin`. **Expected:** Claude Code refuses the command because a deny rule matches, before it runs. (Your lab repo has no remote, so nothing could be pushed anyway.)
4. **Debrief, in pairs:** the CLAUDE.md line *asked*, the deny rule *stopped* it. Now the catch: `Bash(git push *)` matches `git push origin main` but **not** `git -C . push origin main`. A deny rule on a shell command is a strong speed bump, not a wall. What would you add for a real guarantee? (Hints: a `PreToolUse` hook that inspects the command, the sandbox, and branch protection on the server.)

✅ **Checkpoint:** `python check_lab.py 8`.

---

## 9. Project: spec, then TDD, then review

**Why:** for anything bigger than a one-line fix, let Claude **interview you**, write the result to `SPEC.md`, and build it in a **fresh session** that checks itself against tests and the spec.

```mermaid
flowchart LR
    A["1. Interview<br/>AskUserQuestion"] --> B["SPEC.md"]
    B --> C["2. /clear<br/>fresh context"]
    C --> D["3. Failing tests first"]
    D --> E["Implement until green"]
    E --> F["4. Subagent reviews<br/>diff against SPEC.md"]
    F --> G["5. Commit (and PR)"]
```

### 🔵 Project: Expiring contracts *(40 min)*

1. **Interview:**
   ```text
   I want a function that returns all contracts expiring within N days.
   Interview me in detail using the AskUserQuestion tool. Ask about edge
   cases and tradeoffs I might not have considered. Then write a complete
   spec to SPEC.md.
   ```
   Expect questions like: does a contract ending today count? Sorted how? What about a negative N?
2. **Fresh session:** `/clear` (or exit and restart `claude`).
3. **TDD:**
   ```text
   Read SPEC.md. Write failing tests for every behaviour in it before any
   implementation. Show me the tests failing, then implement until they pass.
   ```
4. **Review against the spec:**
   ```text
   Use a subagent to review this diff against SPEC.md. Check every
   requirement is implemented and every edge case has a test. Report gaps
   that affect correctness and skip style.
   ```
   "Skip style" matters: a reviewer asked for problems always finds some.
5. **Ship:** `commit with a descriptive message`. If your copy has a GitHub remote, add `and open a pull request`.

✅ **Checkpoint:** `python check_lab.py 9`, then `python check_lab.py all` for the whole module.

**Debrief:** compare this with a single vague prompt typed into a chat window on day one. At which of the five steps would that version most likely have gone wrong?

Stuck? A worked example of every file from Labs 3 to 9 is in [`solution/`](solution/). Try it yourself first.

---

## 2026 Hands-On Extension

### 🔵 Project: Claude Code on a bigger Python codebase *(40 min)*

Point Claude Code at the course's own lab code, [`Training/Python-Labs-2026`](../Python-Labs-2026/). Make a copy first so you don't change the course files.

1. `cd` into your copy and run `claude --permission-mode manual`, then `/init`. Check the new CLAUDE.md mentions `--mock` and the API rules in that folder's README.
2. In plan mode: `Add a pytest suite for contracts.expected(), covering every branch of the risk rule, including a deadline that has already passed.` Review the plan before approving.
3. Let it implement and run the tests. Check one test by hand against the risk rule.
4. Reuse your Lab 6.1 hook idea: block edits to `contracts.py` unless the new test file exists.
5. Ask your `code-reviewer` subagent (copy it from Lab 4) to review the diff against the README's API rules.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| No approval prompts at all | Session is in auto mode | Start with `claude --permission-mode manual`, or `Shift+Tab` |
| `check_lab.py` says "No lab project" | Different folder | `--path <your folder>` |
| New skill or agent not found | Loaded at start | `/reload-skills` for skills; restart `claude` for agents |
| Hook doesn't fire | Settings not reloaded, or wrong matcher | `/hooks`, restart, `claude --debug` |
| `claude doctor` shows "Invalid settings" | JSON shape wrong | Fix the line it names; `"deny"` must be a list |
| MCP server **failed** | Wrong Python or relative path | Run the command from `.mcp.json` yourself |
| Context fills up fast | Big outputs and file reads | Subagents for searches, `/compact`, `/clear` between tasks |
| Claude edits a file you didn't expect | Advisory instruction ignored | Make it a hook or a deny rule |

**One-page summary:** [Claude_Code_Cheat_Sheet.md](Claude_Code_Cheat_Sheet.md).
