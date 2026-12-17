# Trainer guide: Agentic Systems & Workflow Architecture

## Before the session

```bash
python run_all_checks.py           # every lab and the capstone, offline, PASS/FAIL (about 1 minute)
```
All lines should read PASS. Then, if you will demo live, sign in once (`ant auth login`) and run one lab without
`--mock` to confirm the account works. A full live run of Labs 1 to 7 costs well under $0.50.

Check that students have Python 3.10 or newer. Nobody needs an API key for Parts A, B (mock) or D.

## Timings

| Block | Full day (6 h) | Half day (3 h) |
|---|---|---|
| A. Concepts (`00_Start_Here...`), quiz | 30 min | 20 min (diagrams only) |
| Lab 0 + Lab 1, the loop | 35 min | 25 min |
| Labs 2 and 3, chaining and routing | 50 min | 30 min |
| Break | 15 min | |
| Labs 4 and 5, parallel and orchestrator | 45 min | 25 min |
| Lab 6, evaluator-optimizer | 20 min | 15 min |
| Lunch | | |
| Lab 7, guardrails | 25 min | 20 min |
| Lab 8, Managed Agents (demo or dry run) | 25 min | 10 min (dry run) |
| Workshop, seven scenarios | 25 min | 15 min |
| Design project | 35 min | skip |
| Capstone | 60 to 90 min | homework |

**MCP architecture version (3 hours, after the MCP quick lab the same day):** patterns (50 min), break, [`mcp_agent_lab/`](mcp_agent_lab/README.md) Parts 1 to 4 (20 min each), design review (30 min). It reuses the patterns of Labs 1, 4, 5 and 7, but the tools come from two MCP servers by URL. The full timed day is in [`programme/session-plan-mcp-and-agentic-architecture.md`](../../programme/session-plan-mcp-and-agentic-architecture.md).

## The 5-minute opening demo

1. Show `assets/pattern_ladder.svg`: "Today we climb this ladder, and the main skill is knowing when to stop."
2. Run `python labs/lab5_orchestrator_workers.py --mock`. Point at `rejected Orion Data Systems: no contract on file`.
3. Run it again with `--no-gate`. The brief now states a made-up Orion deadline as fact.
4. Ask: "Which line of code saved us?" (the gate). That question is the whole module.

## Sticking points and fixes

| Symptom | Cause | Fix |
|---|---|---|
| `LAB ERROR (AuthenticationError)` | no sign-in or key | `ant auth login`, or `ANTHROPIC_API_KEY` in `.env`; or use `--mock` |
| `BadRequestError ... temperature` or `thinking` | old code copied from the internet | Sonnet/Opus 5.5 reject sampling settings and disabled thinking: use `output_config.effort` |
| Empty or cut reply, `max_tokens` warning | `max_tokens` too small; thinking uses it too | keep it at 1,500 or more |
| `tool_use ids were found without tool_result` | results sent in separate messages | all results in one user message (Lab 1) |
| Windows: `UnicodeEncodeError` | console code page | the labs print ASCII; for your own code `set PYTHONIOENCODING=utf-8` |
| `asyncio.run() cannot be called from a running event loop` | running async code in Jupyter | the labs use threads, which work in Jupyter |
| `ant: command not found` on Windows | `ant` installs in WSL | run it in WSL, or use `run_session.py --create` |
| Hosted agent can't reach the MCP server | the server is on `localhost` | expose it at a public HTTPS URL, or keep that loop local |
| Live answers worded differently from the guide | expected | the CHECKPOINT line checks facts, not wording |

## Questions students ask

- **"Isn't everything an agent now?"** No. Anthropic's advice is to use the simplest thing that works. Most of today's
  labs are workflows, where your code stays in charge.
- **"Why check in code when the model is smart?"** Code is exact, free and never changes its mind. Use the model for
  what code can't judge.
- **"Why Haiku for workers and Sonnet for planning?"** Planning and writing need judgment; lookups and extraction
  don't. Lab 3's cost line shows the difference. Try `LAB_SMART_MODEL=claude-opus-5-5` for comparison.
- **"Can Managed Agents ask a person for approval?"** Yes, through a custom tool your own code answers. The approval
  logic stays yours, as in Lab 7.

## Assessment

- **Quiz:** the eight questions at the end of Part A (pass mark 6/8).
- **Lab checkpoints:** each lab prints one CHECKPOINT line; students paste theirs into the chat or a shared doc.
- **Capstone:** `capstone/check_capstone.py` gives 4 automatic checks; the rubric in `capstone/README.md` adds 4
  points for a 2-minute walk-through (20 points in total, pass at 14).

## What changed from the earlier version (for returning trainers)

- Model names now match current models (`claude-haiku-5-5`, `claude-sonnet-5-5`); the old demos used retired or dated IDs.
- The voting demo sent `thinking: disabled`, which Sonnet 5.5 rejects, and its answer key ("Monitor") contradicted the
  risk rule. Lab 4 replaces it with one shared answer key.
- The evaluator-optimizer pattern and human approval were missing; Labs 6 and 7 add them.
- The Managed Agents steps were out of date (a session needs an environment; messages are sent as events; `ant` runs
  in WSL on Windows). Lab 8 uses the current flow and has a dry run.
- Every lab now runs offline (`--mock`) with expected output and a checkpoint; `run_all_checks.py` tests them all.
- `agent_loop_demo.py`, `router_demo.py` and `voting_demo.py` were replaced by `labs/`. The 2025 guide
  (`Claude_Course_Session8_Student_Lab_Guide.md`) is kept for reference.
