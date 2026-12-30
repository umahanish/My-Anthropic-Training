# Claude Code & Developer Toolchains: Student Lab Guide
### Module 7: From First Prompt to Production Workflows (updated December 2026)

**Before you start:** read [Part A, the concepts page](00_Start_Here_Claude_Code_Concepts.md) (30 minutes). It has the pictures this guide refers to.

**How the labs work:** every lab runs in *your own copy* of a small IT project, `claude-code-lab`: a contract register with one deliberate bug. You never edit this repository. After each lab, one command tells you whether it worked and, if not, what to do:

```bash
python check_lab.py 3        # checks Lab 3; "all" checks every lab
```

**Legend:** 🟢 Core (everyone) · 🔵 Stretch (fast finishers) · ✅ Checkpoint · 🧯 If it goes wrong · 🪟 Windows note

**Your plan:** a **Claude Pro** plan is enough for every lab. The only paid extra is Lab 6.2 Path B (the Python Agent SDK), and Path A does the same job with your Pro login. See [Doing this module on a Claude Pro plan](PRO_PLAN.md), and type `/model sonnet` in Claude Code at the start of the day so your usage lasts all six hours.

Checked against Claude Code 2.1.353 and the documentation at code.claude.com on 19 December 2026. Menus and wording change often: if a screen looks different, the idea is the same.

**Commands on Windows:** run every command in **PowerShell** unless a lab shows a separate Windows line. `cd ~/claude-code-lab`, `python ...` and `claude ...` work the same in PowerShell, Terminal on macOS and Linux. If `python` isn't found on Windows, use `py`; on macOS, use `python3`.

Each lab number matches a topic in the course outline: Lab 1 is topic 7.1, Lab 2 is topic 7.2, and so on.

| Lab | Topic | In plain words | You will create | Time |
|---|---|---|---|---|
| 0 | Setup | Get the practice project and check your plan | `~/claude-code-lab` | 15 min |
| 1 | 7.1 What is Claude Code? | Install it, ask it to fix a bug, undo the fix | a fixed bug, then rewound | 25 min |
| 2 | 7.2 Explore, plan, code, commit | Make Claude think before it types | a commit | 25 min |
| 3 | 7.3 CLAUDE.md, context, code review | Give Claude a memory, watch its working memory, get a review | `CLAUDE.md` | 25 min |
| 4 | 7.4 Subagents | Build a specialist helper with its own memory | `.claude/agents/code-reviewer.md` | 25 min |
| 5 | 7.5 Skills and MCP servers | Teach Claude a procedure; plug in another system | `.claude/skills/contract-review/`, `.mcp.json` | 25 min |
| 6 | 7.6 Hooks, scripting, GitHub | A script that *stops* Claude; run Claude from code and from GitHub | `.claude/settings.json`, `.claude/hooks/` | 35 min |
| 7 | 7.7 Your own `/command`, context control | Turn a routine into one command | `.claude/skills/fix-bug/` | 25 min |
| 8 | 7.8 Rules and enforced policy | Know which controls *ask* and which *enforce* | `.claude/rules/testing.md`, a deny rule | 25 min |
| 9 | 7.9 Spec to PR with TDD | Spec first, tests next, code last, then review | `SPEC.md`, new tests | 40 min |

---

## 0. Set up the lab project 🟢 *(15 min)*

> 🎯 **You'll build:** your own copy of a small contract-register project, with one bug planted in it, and a quick check that Claude Code will use your Pro plan.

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

### 🟢 Lab 0.2: Check your plan is in charge *(5 min)*

Do this once Claude Code is installed (Lab 1.1), or now if it already is.

1. Make sure no API key is set, because with one Claude Code bills that API account instead of your Pro plan:
   ```bash
   echo "${ANTHROPIC_API_KEY:-not set}"          # macOS / Linux: expect "not set"
   ```
   ```powershell
   if ($env:ANTHROPIC_API_KEY) { "SET" } else { "not set" }   # Windows PowerShell: expect "not set"
   ```
   If it says SET, remove it for this terminal: `unset ANTHROPIC_API_KEY` (macOS/Linux) or `Remove-Item Env:ANTHROPIC_API_KEY` (PowerShell).
   If it comes back in every new terminal, it's saved in your shell profile (`~/.zshrc`, `~/.bashrc`) or, on Windows, in **Settings → System → About → Advanced system settings → Environment Variables**. Remove it there, or ask your trainer.
2. Start `claude`, then type `/status`. **Expected:** the account you signed in with is your claude.ai (Pro) account, not an API key or Console account.
3. Type `/model sonnet`. Sonnet is quick, and it uses less of your five-hour Pro allowance than Opus, the default. Switch any time with `/model opus`.
4. Type `/usage` to see how much of your allowance you've used. Check it again at lunch. Then `/exit`.

✅ **Checkpoint:** `/status` shows your claude.ai account and `/model` shows Sonnet.

---

## 1. What is Claude Code? Install, first prompt, undo (topic 7.1)

> 🎯 **You'll build:** a working Claude Code install, a bug fix that Claude finds and proves with tests, and the skill to undo it.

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
3. Run `claude` once, anywhere, and follow the browser login. Choose your **Claude account** (Pro is all you need for this course), not the Console/API option. Type `/status` to see which account you're using, then `/exit`. Now do [Lab 0.2](#-lab-02-check-your-plan-is-in-charge-5-min) if you skipped it.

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

## 2. The Explore, Plan, Code, Commit workflow (topic 7.2)

> 🎯 **You'll build:** the same fix again, but this time Claude explains the problem and writes a plan you approve before it changes anything, then commits.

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

## 3. CLAUDE.md, context and code review (topic 7.3)

> 🎯 **You'll build:** a `CLAUDE.md` that tells Claude how this project works, and a reviewed, committed change.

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

## 4. Subagents: design, creation and effective use (topic 7.4)

> 🎯 **You'll build:** a read-only `code-reviewer` helper that Claude can hand work to, designed with a four-question checklist.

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

**Design first: four questions for any subagent**

| Question | For our reviewer | Goes in |
|---|---|---|
| 1. **When** should Claude hand work to it? | After Python files change, or when asked for a review | `description` (say *when*, not just *what*) |
| 2. **What may it touch?** | Read only: no `Edit`, no `Write` | `tools` |
| 3. **Which model?** | Sonnet: good at reviews, and easier on your Pro allowance than Opus | `model` |
| 4. **What does it hand back?** | A short list of real problems, most serious first | The instructions under the `---` lines |

**Use a subagent when** a job reads a lot but only the answer matters (searches, reviews, test runs), or when the helper must be locked down. **Stay in the main conversation** for quick back-and-forth edits. **Use a skill** (Lab 5) for a procedure that should run in your main conversation.

Claude Code also has **built-in** subagents you've already been using: **Explore** (read-only searching) and **Plan** (designs the plan in plan mode). Yours sit beside them.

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
3. Read the instructions under the `---` lines. Do they say what to hand back? If not, add: `Report at most 5 findings, most serious first, each with file, line and why it matters. Skip style.`
4. Ask: `Use the code-reviewer subagent to review contract_alerts.py`. **Expected:** a row like `code-reviewer(Review contract_alerts.py)` in the transcript, then a short summary. You can also call it by name: type `@agent-code-reviewer` followed by your request.

✅ **Checkpoint:** `python check_lab.py 4`.

🧯 "No such agent" → Claude Code usually notices new agent files within seconds; if not, exit and restart `claude`.

### 🔵 Lab 4.2 (Stretch): Parallel research *(8 min)*

1. Ask: `Use two subagents in parallel: one maps our test coverage, one reviews error handling in contracts.py.`
2. Press `Ctrl+O` to open the transcript and watch both run. Compare `/context` before and after: the files they read never landed in your context.

**Next, if you have 45 minutes:** [Lesson 7.4b, Subagent model routing](Subagent-Model-Routing/README.md) shows how to give each subagent the right model, so searches run on Haiku and only the final check uses Opus. It makes a Pro allowance go much further.

---

## 5. Skills and MCP servers (topic 7.5)

> 🎯 **You'll build:** a `contract-review` skill Claude uses by itself when it's relevant, and a connection to the MCP server you built in Module 6.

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

**Next, if you have 60 minutes:** [Lesson 7.5b, GitHub field guide](GitHub-Field-Guide/README.md) checks the 25 "must-have" community repos for Claude Code one by one, then has you vet repositories before installing them and turn a set-up copied from READMEs into a safe, pinned, read-only one. Offline, Pro plan.

---

## 6. Hooks, scripting and GitHub (topic 7.6)

> 🎯 **You'll build:** a hook that stops Claude editing the tests, a script that runs Claude Code without you typing, and (stretch) `@claude` on a GitHub pull request.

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

### 🟢 Lab 6.2: Run the agent loop from a script *(15 min)*

**Why:** so far you've typed every prompt. Teams also run Claude Code from scripts, scheduled jobs and CI. The loop is the same (read, act, check); only the driver changes.

There are two ways. **Path A works on a Pro plan and is the one to do in class.** Path B is for people with an API account.

| | Path A: `claude -p` (headless mode) | Path B: Python Agent SDK |
|---|---|---|
| Signs in with | Your Claude Pro login, like the terminal | An API key (pay as you go) |
| Install | Nothing new | `pip install claude-agent-sdk` |
| Good for | Scripts, scheduled jobs, CI | Building your own agent app in Python |
| File | [`headless_demo.py`](headless_demo.py) | [`sdk_demo.py`](sdk_demo.py) |

**Path A (Pro plan, no API key):**

1. Make a fresh copy with the bug, so Claude has something to fix:
   ```bash
   python setup_lab.py --dest ~/sdk-lab
   ```
2. See what will run, without running it:
   ```bash
   python headless_demo.py --dry-run
   ```
   **Expected:** a `claude -p "Review contract_alerts.py ..."` command with `--output-format json`, `--permission-mode acceptEdits`, an `--allowedTools` list and `--max-turns 15`. The script takes no typed paths or values, only on/off switches, so nothing a user types can change the command it runs. That's a guardrail too.
3. Run it for real (it always works in `~/sdk-lab`; add `--opus` to use Opus):
   ```bash
   python headless_demo.py
   ```
   **Expected:** after a minute or two, Claude's summary of the fix and the test output, then `Done: turns=..., permission denials=0`.
4. Check its work yourself: `cd ~/sdk-lab` then `python -m pytest -q` → `5 passed`.
5. Open [`headless_demo.py`](headless_demo.py) and find three guardrails: `--allowedTools` (only these tools run without asking), `--max-turns` (stops a runaway loop), and the check that refuses to run while `ANTHROPIC_API_KEY` is set. Where could a script like this save your team time?

You can type the same thing by hand, too:
```bash
claude -p "what does report.py do?" --output-format json
```

🧯 `ANTHROPIC_API_KEY is set` → good catch: see [Lab 0.2](#-lab-02-check-your-plan-is-in-charge-5-min). `Not logged in` → run `claude` once and sign in. `permission denials=1` or more → Claude tried a tool that wasn't on the list; that's the guardrail working.

**Path B (optional, API key and credit needed):**

The [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) runs the same agent loop from your own Python, and it signs in with an API key from the [Claude Console](https://platform.claude.com), billed per use. A Pro plan doesn't cover it.

1. `python -m pip install claude-agent-sdk`.
2. Set the key **only in this terminal**, and don't start `claude` here afterwards (it would bill the key instead of your Pro plan):
   ```bash
   export ANTHROPIC_API_KEY=sk-ant-...           # macOS / Linux
   ```
   ```powershell
   $env:ANTHROPIC_API_KEY = "sk-ant-..."          # Windows PowerShell
   ```
3. Dry run: `python sdk_demo.py --dry-run` shows the options without calling the API.
4. Real run: `python sdk_demo.py --lab ~/sdk-lab` (make a fresh copy first with `python setup_lab.py --dest ~/sdk-lab --force`). It is capped at 15 turns and US$0.50.
   **Expected:** text from Claude, `[tool] Read`, `[tool] Edit`, `[tool] Bash` lines, then `Done: success, turns=..., cost=$...`.
5. Close this terminal when you're done, so the key doesn't linger.

### 🔵 Lab 6.3 (Stretch): GitHub Actions with your Pro plan *(15 min)*

**You need:** a free github.com account, a repository you own, and the [GitHub CLI](https://cli.github.com) (`gh auth login`). The Claude GitHub app gets read and write access to the repository you choose, so use a practice repository.

1. Push a copy of your lab project to a new **private** repository you own.
2. In Claude Code, inside that project, run `/install-github-app`. Install the Claude GitHub app on that one repository when the browser opens, then go back to Claude Code.
3. When it asks how the workflow should sign in, choose **a long-lived token from your Claude subscription**. Runs then use your Pro plan. (The other choice, an API key, bills an API account.)
4. Merge the pull request it opens. Then open an issue or a pull request and comment `@claude summarize this repository`. **Expected:** within a couple of minutes, Claude replies in a comment.

**Manual setup**, if `/install-github-app` fails or you want to see every piece:
1. Install the [Claude GitHub app](https://github.com/apps/claude) on your repository.
2. In a terminal, run `claude setup-token`, sign in, and copy the token it prints. Treat it like a password.
3. In the repository on GitHub: **Settings → Secrets and variables → Actions → New repository secret**, name `CLAUDE_CODE_OAUTH_TOKEN`, paste the token.
4. Copy [`solution/.github/workflows/claude.yml`](solution/.github/workflows/claude.yml) into your repository as `.github/workflows/claude.yml`, commit and push.

ℹ️ Anthropic's automatic **Code Review** product, which reviews every pull request with no workflow file, needs a Team or Enterprise plan. On Pro, the workflow above plus `/code-review` in your terminal does the same job.

---

## 7. Your own `/command` and context control (topic 7.7)

> 🎯 **You'll build:** a `/fix-bug` command that runs a test-first bug fix in one line, and the habits that keep a long session sharp.

**Why:** custom commands **are** skills. `disable-model-invocation: true` means only *you* can start it, by typing `/name`. `$ARGUMENTS` becomes whatever you type after the name. (Old `.claude/commands/*.md` files still work, but use skills for new work.)

### 🟢 Project 7.1: Build `/fix-bug` *(20 min)*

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

### 🔵 Lab 7.2 (Stretch): Advanced context control *(10 min)*

Context is Claude's working memory, and a full one makes Claude slower, costlier and more forgetful. Five tools, from lightest to heaviest:

| Tool | What it does | Use it when |
|---|---|---|
| `@file` | Puts one file into the conversation, e.g. `explain @contracts.py` | You know exactly which file matters |
| `!command` | Runs a command yourself; Claude sees the output, e.g. `!git status` | You want Claude to see a result without it running anything |
| `/compact [focus]` | Replaces the conversation with a summary | Same task, long conversation |
| `/rewind` → **Summarize from here** | Keeps the start, summarises from a message you pick | One detour filled the context |
| `/clear` | Starts empty | New, unrelated task |

Now make a command whose work never enters your conversation:

1. Create `.claude/skills/explain-history/SKILL.md`:
   ```markdown
   ---
   name: explain-history
   description: Explain what changed recently and why
   disable-model-invocation: true
   context: fork
   agent: Explore
   ---

   Recent commits:
   !`git log --oneline -5`

   Explain in plain words what these commits changed and which files they touched.
   Answer in at most 8 lines.
   ```
   - `context: fork` runs the skill in a **subagent** (Lab 4), so the files it reads stay out of your conversation.
   - `agent: Explore` picks the built-in read-only subagent.
   - `` !`git log --oneline -5` `` runs **before** Claude sees the skill: Claude gets the real commit list, not the command.
2. `/context` and note the number. Run `/explain-history`. Then `/context` again: it barely moved, because only the 8-line answer came back.

---

---

## 8. Rules: guardrails, constraints and enforced policy (topic 7.8)

> 🎯 **You'll build:** a rule that only loads for test files, and a deny rule that blocks `git push` whatever Claude decides.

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
     "deny": ["Bash(git push *)", "PowerShell(git push *)"]
   }
   ```
   🪟 Two rules because Claude Code runs commands through **Bash** on macOS, Linux and Windows with Git for Windows, but through **PowerShell** on Windows without Git Bash. A `Bash(...)` rule doesn't cover the PowerShell tool.
3. Restart `claude` and ask: `push this branch to origin`. **Expected:** Claude Code refuses the command because a deny rule matches, before it runs. (Your lab repo has no remote, so nothing could be pushed anyway.)
4. **Debrief, in pairs:** the CLAUDE.md line *asked*, the deny rule *stopped* it. Now the catch: `Bash(git push *)` matches `git push origin main` but **not** `git -C . push origin main`. A deny rule on a shell command is a strong speed bump, not a wall. What would you add for a real guarantee? (Hints: a `PreToolUse` hook that inspects the command, the sandbox, and branch protection on the server.)

✅ **Checkpoint:** `python check_lab.py 8`.

**Where each guardrail lives** (keep this table: it's the summary of Labs 3, 6 and 8)

| Control | Kind | Example from the labs | Can Claude ignore it? |
|---|---|---|---|
| `CLAUDE.md` | Advisory | "Never run git push" | Yes, rarely |
| `.claude/rules/*.md` | Advisory, loads for matching files | Testing rules | Yes, rarely |
| `permissions.ask` | Enforced: always asks you | `"ask": ["Bash(git commit *)"]` | No, Claude Code asks every time |
| `permissions.deny` | Enforced: always refuses | `Bash(git push *)` | No, but a reworded command can slip past |
| `PreToolUse` hook | Enforced: your code decides | `protect_tests.py` | No |
| Sandbox, branch protection, CI | Enforced outside Claude Code | Module 10 | No |

Rules are checked in the order **deny, then ask, then allow**: a deny always wins, even over a more specific allow.

### 🔵 Lab 8.3 (Stretch): A rule that asks *(5 min)*

1. Add both of these beside `"deny"` in `.claude/settings.json`: an **allow** rule and an **ask** rule for the same command.
   ```json
   "allow": ["Bash(git commit *)", "PowerShell(git commit *)"],
   "ask":   ["Bash(git commit *)", "PowerShell(git commit *)"],
   ```
2. Restart `claude`, make a small change and ask Claude to commit it. **Expected:** Claude Code asks before the commit, even though an allow rule matches: ask beats allow, just as deny beats both.
3. Remove both lines when you're done, so the next lab isn't slowed down.

ℹ️ In a company, an admin can push these same rules to every developer so nobody can switch them off (*managed settings*). Pushing them centrally from claude.ai needs a Team or Enterprise plan; on Pro you commit `.claude/settings.json` to the repository instead, as you just did.

---

## 9. Project: spec to PR with test-driven development (topic 7.9)

> 🎯 **You'll build:** a new feature that starts as an interview, becomes a written spec, then failing tests, then code, then a reviewed commit (and a pull request if you have GitHub).

**Why:** for anything bigger than a one-line fix, let Claude **interview you**, write the result to `SPEC.md`, and build it in a **fresh session** that checks itself against tests and the spec.

**Test-driven development (TDD) in one sentence:** write a test that fails because the feature doesn't exist yet (*red*), then write just enough code to make it pass (*green*). With an agent this matters even more: the tests are the finish line Claude can check by itself, and they stop it declaring victory early.

```mermaid
flowchart LR
    A["1. Interview<br/>AskUserQuestion"] --> B["SPEC.md"]
    B --> C["2. /clear<br/>fresh context"]
    C --> D["3. Failing tests<br/>red commit"]
    D --> E["4. Code until green<br/>green commit"]
    E --> F["5. Subagent reviews<br/>diff against SPEC.md"]
    F --> G["6. Pull request"]
```

### 🟢 Project: Expiring contracts *(40 min)*

1. **Interview:**
   ```text
   I want a function that returns all contracts expiring within N days.
   Interview me in detail using the AskUserQuestion tool. Ask about edge
   cases and tradeoffs I might not have considered. Then write a complete
   spec to SPEC.md.
   ```
   Expect questions like: does a contract ending today count? Sorted how? What about a negative N?
2. **Fresh session:** `/clear` (or exit and restart `claude`).
3. **TDD, red first:**
   ```text
   Read SPEC.md. Write failing tests for every behaviour in it, but no
   implementation yet. Run them and show me they fail. Then commit only the
   tests with the message "Add failing tests for expiring_within".
   ```
   **Expected:** new tests that fail (usually with `ImportError` or `AttributeError`, because the function doesn't exist yet) and a commit that holds only test files.
4. **Then green:**
   ```text
   Now implement until every test passes. Don't change the tests.
   Run python -m pytest -q and show the output, then commit.
   ```
   Your Lab 8 testing rule and Lab 6 hook are still on guard here. Look at `git log --oneline -3`: a red commit, then a green one. A reviewer can see the tests came first.
5. **Review against the spec:**
   ```text
   Use a subagent to review this diff against SPEC.md. Check every
   requirement is implemented and every edge case has a test. Report gaps
   that affect correctness and skip style.
   ```
   "Skip style" matters: a reviewer asked for problems always finds some.
6. **Ship as a pull request** (needs the GitHub repository from Lab 6.3 and the `gh` command; otherwise stop at the commits):
   ```text
   Create a branch called feature/expiring-within, push it, and open a pull
   request. Use SPEC.md for the description and list the tests you added.
   ```
   Your Lab 8 deny rule will stop Claude at `git push`, and no approval can override a deny rule. That's the guardrail doing its job: run the push yourself in a second terminal (`git push -u origin feature/expiring-within`), then tell Claude to carry on and open the pull request with `gh pr create`. If you set up Lab 6.3, comment `@claude review this against SPEC.md` on the pull request.

✅ **Checkpoint:** `python check_lab.py 9`, then `python check_lab.py all` for the whole module.

**Debrief:** compare this with a single vague prompt typed into a chat window on day one. At which of the six steps would that version most likely have gone wrong?

**Next, if you have 90 minutes:** [Lesson 7.9b, one coding agent, two designs](Coding-Agent-Side-by-Side/README.md) maps LangChain's "How to build a company coding agent" part by part to Claude Code, then has you rebuild it on your Pro plan: rules, a skill, a token guard, a push limit and your approval before every push and pull request. No API key.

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
| New skill or agent not found | Not picked up yet | `/reload-skills` for skills; for agents wait a few seconds or restart `claude` |
| "Usage limit reached" | Your Pro plan's five-hour allowance is used up | The message says when it resets. Pair with a neighbour; next time `/model sonnet` and `/clear` between labs ([Pro plan notes](PRO_PLAN.md)) |
| Claude Code offers API credits, or `/status` shows an API key | `ANTHROPIC_API_KEY` is set | Remove it (Lab 0.2), then `claude auth logout` and `claude auth login` with your Claude account |
| `git push` refused on Windows despite no rule, or allowed despite one | Claude used PowerShell, not Bash | Add the `PowerShell(...)` twin of each `Bash(...)` rule (Lab 8.2) |
| Hook doesn't fire | Settings not reloaded, or wrong matcher | `/hooks`, restart, `claude --debug` |
| `claude doctor` shows "Invalid settings" | JSON shape wrong | Fix the line it names; `"deny"` must be a list |
| MCP server **failed** | Wrong Python or relative path | Run the command from `.mcp.json` yourself |
| Context fills up fast | Big outputs and file reads | Subagents for searches, `/compact`, `/clear` between tasks |
| Claude edits a file you didn't expect | Advisory instruction ignored | Make it a hook or a deny rule |

**One-page summary:** [Claude_Code_Cheat_Sheet.md](Claude_Code_Cheat_Sheet.md).
