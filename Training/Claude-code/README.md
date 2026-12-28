# Module 7: Claude Code & Developer Toolchains

Claude Code is an AI coding agent that works in your terminal: it reads your project, runs commands, edits files and checks its own work, while you decide what it may do.

**A Claude Pro plan is enough for the whole module.** Read [Doing this module on a Claude Pro plan](PRO_PLAN.md) before class (5 minutes): what works, what needs Team or Enterprise, and how to make your usage last the day.

Follow the four parts in order:

| Part | Start with | Time |
|---|---|---|
| **A. Concepts** | [`00_Start_Here_Claude_Code_Concepts.md`](00_Start_Here_Claude_Code_Concepts.md): the agent loop, permission modes, context, the `.claude/` toolkit, advisory versus enforced, with diagrams and a quiz | 30 min |
| **B. Labs** | [`Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md`](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md) Labs 0 to 6: install, plan mode, CLAUDE.md, subagents, skills, MCP, hooks, scripting | 3 h |
| **C. Projects** | Same guide, Labs 7 to 9: your own `/fix-bug` command, rules and deny rules, spec to TDD to pull request | 1.5 h |
| **D. Capstone** | [`capstone/README.md`](capstone/README.md): set up Claude Code for your own team's repository, with a rubric | 60-90 min |

Also: [`Claude_Code_Cheat_Sheet.md`](Claude_Code_Cheat_Sheet.md) (one page) and, for trainers, [`TRAINER_GUIDE.md`](TRAINER_GUIDE.md) (timings, demo script, sticking points, assessment).

```mermaid
flowchart LR
    A["A. Concepts<br/>how the agent works"] --> B["B. Labs 0-6<br/>one tool at a time"]
    B --> C["C. Labs 7-9<br/>combine them"]
    C --> D["D. Capstone<br/>your own repo"]
```

## Course outline to lab map

Each topic in the course outline has one lab with the same number, and every lab ends with a checkpoint you can run.

| Topic | Title | Type | Lab | What you build | Pro plan |
|---|---|---|---|---|---|
| 7.1 | What is Claude Code? Installation & First Prompt | Lab | [Lab 1](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#1-what-is-claude-code-install-first-prompt-undo-topic-71) | A bug fix Claude proves with tests, then undoes | ✅ |
| 7.2 | The Explore-Plan-Code-Commit Workflow | Lab | [Lab 2](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#2-the-explore-plan-code-commit-workflow-topic-72) | A planned, committed fix | ✅ |
| 7.3 | CLAUDE.md, Context Management & Code Review | Lab | [Lab 3](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#3-claudemd-context-and-code-review-topic-73) | `CLAUDE.md`, a reviewed change | ✅ |
| 7.4 | Subagents: Design, Creation & Effective Use | Lab | [Lab 4](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#4-subagents-design-creation-and-effective-use-topic-74) | A read-only reviewer subagent | ✅ |
| 7.5 | Skills in Claude Code & MCP Server Integration | Lab | [Lab 5](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#5-skills-and-mcp-servers-topic-75) | A skill and your Module 6 MCP server | ✅ |
| 7.6 | Hooks, the SDK & GitHub Integration | Lab | [Lab 6](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#6-hooks-scripting-and-github-topic-76) | A blocking hook, a scripted run, `@claude` on GitHub | ✅ (Python SDK path needs an API key) |
| 7.7 | Custom Commands & Advanced Context Control | Project | [Lab 7](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#7-your-own-command-and-context-control-topic-77) | `/fix-bug`, a forked-context command | ✅ |
| 7.8 | Rules: Guardrails, Constraints & Enforceable Policies | Lab | [Lab 8](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#8-rules-guardrails-constraints-and-enforced-policy-topic-78) | A path-scoped rule, deny and ask rules | ✅ |
| 7.4b | Extra lesson: use the right model for each job | Lab | [Subagent model routing](Subagent-Model-Routing/README.md) | Three Haiku helpers and an Opus reviewer that share one task | ✅ |
| 7.5b | Extra lesson: choose and vet community skills, plugins and MCP servers | Lab | [GitHub field guide](GitHub-Field-Guide/README.md) | Verdicts on 25 popular repos, a vetting card, a safe pinned `.mcp.json` with deny rules | ✅ (offline) |
| 7.9 | Spec-to-PR Workflow & Test-Driven Development with Agents | Project | [Lab 9](Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#9-project-spec-to-pr-with-test-driven-development-topic-79) | Spec, red and green commits, a pull request | ✅ |
| 7.9b | Extra lesson: one coding agent, two designs (LangChain's company coding agent next to Claude Code) | Lab | [Coding agent side by side](Coding-Agent-Side-by-Side/README.md) | Rules, a skill, a token guard, a push limit and approval before push and PR; Claude opens two pull requests that you review and merge | ✅ (no API key) |

## Quick start

```bash
python setup_lab.py                    # makes your own lab project in ~/claude-code-lab
cd ~/claude-code-lab
python -m pip install -r requirements.txt
python -m pytest -q                    # expect: 1 failed, 4 passed (the bug you'll fix)
claude --permission-mode manual        # start Claude Code; see every approval
```

Then, inside Claude Code: `/model sonnet` (makes your Pro allowance last) and `/status` (check you're signed in with your Claude account).

On Windows, use PowerShell: the same commands work, with `cd $HOME\claude-code-lab` if `~` gives you trouble.

After each lab, from this folder:

```bash
python check_lab.py 1                  # PASS, or FAIL with what to do next
python check_lab.py all                # the whole module
```

## What you need

| Item | Notes |
|---|---|
| Python 3.10+ and Git | Git for Windows on Windows |
| Claude Code | Install steps in Lab 1.1 |
| A Claude account | **Pro is enough.** Max, Team and Enterprise work too |
| Module 6 venv with FastMCP | Lab 5.2 only (connects `Training/MCP/contract_server.py`) |
| A GitHub account and the `gh` CLI | Optional: Lab 6.3 and the pull request step of Lab 9 |
| `ANTHROPIC_API_KEY` | Optional: Lab 6.2 Path B (Python Agent SDK) only. Keep it **unset** otherwise, or Claude Code bills the API instead of your plan |

## Files

| File | What it is |
|---|---|
| `00_Start_Here_Claude_Code_Concepts.md` | Part A: concepts, diagrams, glossary, quiz |
| `Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md` | Parts B and C: the labs, with expected output and a checkpoint per lab |
| `lab-repo/` | The starter project students copy: a contract register with one deliberate bug |
| `setup_lab.py` | Copies `lab-repo/` to `~/claude-code-lab` and makes the first Git commit (`--dest`, `--force`) |
| `check_lab.py` | Lab checker: `python check_lab.py N` (1 to 9, or `all`; `--path` for another folder) |
| `solution/` | Worked example of the files students create in Labs 3 to 9, plus `solution/.github/workflows/claude.yml` for Lab 6.3 |
| `PRO_PLAN.md` | What works on a Pro plan, what needs Team or Enterprise, and how to make usage last |
| `headless_demo.py` | Lab 6.2 Path A: run the agent loop from a script with `claude -p` and your Pro login (`--dry-run` runs nothing) |
| `sdk_demo.py` | Lab 6.2 Path B (optional): the same agent loop from Python with the Agent SDK and an API key (`--dry-run` needs no key) |
| `images/` | SVG diagrams used in Part A and the guide |
| `Subagent-Model-Routing/` | Lesson 7.4b: give each job the smallest model that does it well (Haiku search, Sonnet edits, Opus review), with a lab, checker and trainer notes |
| `GitHub-Field-Guide/` | Lesson 7.5b: the 25 "must-have" GitHub repos for Claude Code checked one by one (keep, maybe, skip), a vetting card, an offline scanner and config checker, a lab and trainer notes |
| `Coding-Agent-Side-by-Side/` | Lesson 7.9b: LangChain's "How to build a company coding agent" mapped part by part to Claude Code, what doesn't carry over, the token-pattern guardrail lesson, a Windows guide to the local LangChain run, a Pro-plan lab with checker and trainer notes |
| `capstone/` | Part D: brief, rubric and `check_capstone.py` (checks any repo's setup) |
| `run_all_checks.py` | Trainer pre-flight: runs every lab end to end with the solution, no API key needed |
| `Claude_Course_Session7_Student_Lab_Guide.md` | Older guide, kept for reference |
