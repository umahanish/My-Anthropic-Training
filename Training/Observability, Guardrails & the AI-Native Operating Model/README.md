# Module 10: Observability, Guardrails and the AI-Native Operating Model

How to see what an agent did, stop it doing harm, and prove a change didn't make it worse. Every lab below
runs from this folder with **no API key** and needs nothing from earlier modules.

```mermaid
flowchart LR
    C["Start here<br/>concepts, 20 min"] --> A["Lab A<br/>build tracing and guards<br/>75 to 90 min"]
    A --> B["Lab B<br/>Claude Code telemetry,<br/>hook, sandbox, 60 min"]
    B --> E["Lab C<br/>evals and a CI gate<br/>45 min"]
    E --> D["Lab D<br/>SDK tracing<br/>20 min"]
    D --> W["Workshops and<br/>case studies, 65 min"]
    W --> K["Capstone<br/>ship release 2 safely<br/>90 min"]
```

| Part | Start with | Time |
|---|---|---|
| **Concepts** | [`00_Start_Here_Concepts.md`](00_Start_Here_Concepts.md): the production loop, signals, defence in depth, ASR and FPR, evals, with diagrams and a quiz | 20 min |
| **Lab A. Build it** | [`labs/build_your_own`](labs/build_your_own/README.md): add tracing, redaction, cost and four guards to an agent, in 7 checked steps | 75 to 90 min |
| **Lab B. Claude Code** | [`labs/claude_code`](labs/claude_code/README.md): OpenTelemetry, a guard hook with an audit log, what the sandbox does and doesn't do | 60 min |
| **Lab C. Evals** | [`labs/evals`](labs/evals/README.md): cases from real failures, pass@k and pass^k, a baseline and a CI gate | 45 min |
| **Lab D. SDK tracing** | [`labs/sdk_tracing`](labs/sdk_tracing/README.md): OpenTelemetry spans from the Anthropic Python SDK | 20 min |
| **Workshops** | [Student lab guide](Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md), sections 4 to 6 (skills upkeep, operating model, business case) and Lab 7.3 (jailbreak red team) | 65 min, plus 90 optional |
| **Capstone** | [`capstone`](capstone/README.md): four incidents, one release, a runbook and a 5-minute readout | 90 min |

Also: [`Observability_Guardrails_Cheat_Sheet.md`](Observability_Guardrails_Cheat_Sheet.md) (one page) and,
for trainers, [`TRAINER_GUIDE.md`](TRAINER_GUIDE.md) (timings, demo script, sticking points, answers).

## Quick start

```bash
python run_all_checks.py                 # every lab, PASS or FAIL, no API key, no network
cd labs/build_your_own && python run_agent.py   # see the unguarded agent do harm
```

Labs A to C and the capstone need only Python 3.10 or newer. Lab D needs two packages:

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux: .venv/bin/python -m pip install -r requirements.txt
```

Lab B needs Claude Code for parts B1 and B3. Its hook and tests (part B2) run with Python alone.

## Going live

Labs A, C and D each have a `--live` flag that sends the same requests to Claude Opus 5.5. Sign in with
`ant auth login` (or set `ANTHROPIC_API_KEY`). Live calls use the API's server-side fallbacks, so a request
the model declines is retried on a fallback model instead of failing; the code still checks for a refusal.

## Files

| File | What it is |
|---|---|
| `00_Start_Here_Concepts.md` | Concepts first: diagrams, glossary, quiz |
| `labs/build_your_own/` | Lab A: `my_ops.py` starter, `check_step.py` checker, `my_ops_solution.py`, `run_agent.py`, `trace_view.py` |
| `labs/claude_code/` | Lab B: `.claude/hooks/guard_bash.py`, `test_hook.py`, example settings, telemetry scripts |
| `labs/evals/` | Lab C: `cases.jsonl`, `run_evals.py`, `baseline.json`, `model_grader.py` |
| `labs/sdk_tracing/` | Lab D: `trace_sdk_demo.py` and a local stand-in for the Messages API |
| `capstone/` | Brief, incidents, runbook template, rubric, worked example, `check_capstone.py` |
| `images/` | SVG diagrams for this module, plus the PNGs the lab guide already used |
| `run_all_checks.py` | Trainer pre-flight: runs every check |
| `Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md` | The lab guide, with the learning path and December 2026 corrections |
| `Claude_Course_Session10_Student_Lab_Guide.md` | The original guide, kept as it was |
