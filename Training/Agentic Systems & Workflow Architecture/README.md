# Module 8: Agentic Systems & Workflow Architecture

Learn the patterns behind production agents, from one prompt to a hosted agent, and when to stop climbing.
Every lab runs offline first (`--mock`), prints the expected output and ends with a CHECKPOINT line you can verify.

![The pattern ladder](assets/pattern_ladder.svg)

Follow the four parts in order:

| Part | Start with | Time |
|---|---|---|
| **A. Concepts** | [`00_Start_Here_Agentic_Concepts.md`](00_Start_Here_Agentic_Concepts.md): plain-language guide, a diagram for every pattern, decision tree, quiz | 30 min |
| **B. Build** | [`Claude_Course_Session8_Student_Lab_Guide_2026_Claude.md`](Claude_Course_Session8_Student_Lab_Guide_2026_Claude.md): Labs 0 to 8 in [`labs/`](labs) and [`managed_agents/`](managed_agents) | 3 to 3.5 h |
| **C. Design** | the same guide, part C: workshop (seven scenarios) and a design project | 60 min |
| **D. Apply** | [`capstone/README.md`](capstone/README.md): IT incident triage, graded offline, with a rubric | 60 to 90 min |

Also: [`Agentic_Patterns_Cheat_Sheet.md`](Agentic_Patterns_Cheat_Sheet.md) (one page) and, for trainers,
[`TRAINER_GUIDE.md`](TRAINER_GUIDE.md) (timings, demo script, sticking points, assessment).

## Quick start
```bash
python -m venv .venv
# Windows: .\.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux: .venv/bin/python -m pip install -r requirements.txt
python run_all_checks.py                 # every lab and the capstone, PASS/FAIL, no API key needed
cd labs && python lab1_agent_loop.py --mock
```
For live runs, sign in with `ant auth login`, or set `ANTHROPIC_API_KEY` (a `.env` file in this folder or the
repository root works too).

## Labs and patterns

| Lab | File | Pattern | Key idea |
|---|---|---|---|
| 0 | Console Workbench | augmented LLM | without tools, Claude can only guess |
| 1 | `labs/lab1_agent_loop.py` | agent loop | step limit, `is_error`, results in one message |
| 2 | `labs/lab2_prompt_chaining.py` | prompt chaining | a gate in code stops bad data early |
| 3 | `labs/lab3_routing.py` | routing | cheap model for easy work; unsure goes up; actions go to a person |
| 4 | `labs/lab4_parallelization.py` | sectioning and voting | parallel calls; a split vote is a signal |
| 5 | `labs/lab5_orchestrator_workers.py` | orchestrator-workers | a planner can ask for work you can't do: gate it |
| 6 | `labs/lab6_evaluator_optimizer.py` | evaluator-optimizer | check facts in code, tone with a grader, cap the rounds |
| 7 | `labs/lab7_human_approval.py` | guardrails | policy check, human approval, audit log |
| 8 | `managed_agents/` | hosted agent | Agent and Environment once, a Session per run |
| MCP | `mcp_agent_lab/architecture_lab.py` | single agent, planner and workers, orchestrator and specialists, failure handling | the same patterns on real MCP servers reached by URL ([guide](mcp_agent_lab/README.md)) |

## Files
| File | What it is |
|---|---|
| `labs/agentlab.py` | shared helpers: models, `ask()`, mock client, cost ledger, friendly errors |
| `labs/contracts_data.py` | the five contracts and the one answer key every lab is checked against |
| `labs/wire_check.py` | the offline request checker behind `LAB_WIRE_TEST=1` |
| `managed_agents/` | agent and environment definitions for `ant apply`, and `run_session.py` (`--dry-run` needs no key) |
| `capstone/` | brief and rubric, `triage_starter.py` (your TODOs), `triage_solution.py`, `check_capstone.py` |
| `assets/` | SVG diagrams (the agent loop one is animated) |
| `images/` | the original PNG diagrams |
| `run_all_checks.py` | trainer pre-flight: every lab in mock and wire-test mode |
| `mcp_agent_lab/` | architecture lab on the Module 6 quick-lab MCP servers, with `check_lab.py` (needs `fastmcp`: `pip install -r mcp_agent_lab/requirements.txt`) |
| `Claude_Course_Session8_Student_Lab_Guide.md` | the 2025 guide, kept for reference |
