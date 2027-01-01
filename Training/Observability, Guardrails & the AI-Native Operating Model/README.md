# Module 10: Observability, Guardrails and the AI-Native Operating Model (5 hours)

Instrumenting agentic systems for production, enforcing safe operating boundaries, and leading the
organisational shift to AI-native delivery.

In plain words, this module answers four questions about an agent in production:

1. **What did it do?** (observability, 10.1)
2. **What is it never allowed to do?** (guardrails, 10.2)
3. **Is it getting better or worse?** (evals, 10.3)
4. **How do people and the business run it?** (maintenance, operating model, business case, 10.4 to 10.6)

**Works on a Claude Pro plan.** Every lab runs from this folder with **no API key**. Lab B uses Claude Code,
which is included in Pro. See [PRO_PLAN_GUIDE.md](PRO_PLAN_GUIDE.md) for what needs API billing or a Team or
Enterprise plan (nothing in the core path does).

## The six topics and where each one lives

| Topic | Title | Type | Do this | Time |
|---|---|---|---|---|
| **10.1** | Production Observability: Logging, Tracing and Monitoring Agent Runs | Lab | [Concepts](00_Start_Here_Concepts.md) sections 1 and 2, then [Lab A](labs/build_your_own/README.md) steps 0 to 3, then [Lab B](labs/claude_code/README.md) part B1 | 60 min |
| **10.2** | Guardrails: Permission Scopes, Sandboxing and Human-in-the-Loop Checkpoints | Lab | [Lab A](labs/build_your_own/README.md) steps 4 to 7, then [Lab B](labs/claude_code/README.md) parts B2 and B3 | 65 min |
| **10.3** | Feedback Loops: Eval Regression and Continuous Improvement | Lab | [Lab C](labs/evals/README.md) | 40 min |
| **10.4** | Maintaining Skills, Subagents and CLAUDE.md Over Time | Workshop | [Workshop handout](workshops/10.4_Maintaining_Skills_Subagents_and_CLAUDE_md.md) with `audit_artifacts.py` | 35 min |
| **10.5** | The AI-Native Operating Model: Restructuring Roles and Review Processes | Workshop | [Workshop handout](workshops/10.5_AI_Native_Operating_Model.md) | 40 min |
| **10.6** | Business Case Closure: ROI, Adoption Metrics and Executive Sign-off | Case Studies | [Case study handout](case_studies/10.6_Business_Case_ROI_and_Sign_off.md) with `roi_calculator.py` | 40 min |

**Updated 28 December 2026:** [what changed after 19 December](December_2026_Updates.md): METR's test of
Anthropic's agent monitoring, a token leaked through an MCP server's error messages, a memory server
with no authentication, the `pymilvus` 3.0.6 supply-chain attack, Opus 5.6 and Sonnet 5.6, and saved
logins. Each item fits inside the day below.

Optional, for homework or a second day: [Lab D](labs/sdk_tracing/README.md) (SDK tracing, 20 min), the
[capstone](capstone/README.md) (ship release 2 safely, 90 min) and Lab 7.3 in the
[lab guide](Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md) (jailbreak red team with Ollama, 90 min).

## The 5-hour day

| Start | Topic | What happens |
|---|---|---|
| 0:00 | 10.1 | Concepts: the production loop and the three signals (10 min). Lab A steps 0 to 3: spans, redaction, cost (35 min). Lab B1: Claude Code telemetry in the console (15 min) |
| 1:00 | 10.2 | Lab A steps 4 to 7: input, output and tool guards, ASR and FPR (35 min). Lab B2: guard hook with an audit log (15 min). Lab B3: what the sandbox does and doesn't do (15 min) |
| 2:05 | | Break (10 min) |
| 2:15 | 10.3 | Lab C: eval cases from real failures, pass@k and pass^k, a CI gate (40 min) |
| 2:55 | 10.4 | Workshop: audit a neglected CLAUDE.md, skill and subagent; write a maintenance plan (35 min) |
| 3:30 | | Break (10 min) |
| 3:40 | 10.5 | Workshop: redesign a review process for a team that uses agents every day (40 min) |
| 4:20 | 10.6 | Case studies: three real customer stories, a worked ROI example, a one-page sign-off (40 min) |
| 5:00 | | End |

```mermaid
flowchart LR
    O["10.1 Observe<br/>spans, metrics, events"] --> G["10.2 Guard<br/>layers, hooks, sandbox"]
    G --> E["10.3 Evaluate<br/>cases from failures, gate"]
    E --> M["10.4 Maintain<br/>owner, review, eval"]
    M --> P["10.5 People<br/>review moves to verification"]
    P --> B["10.6 Business case<br/>baseline, adoption, outcome"]
    E -. "every incident becomes a case" .-> O
```

## Quick start

**First time with these labs?** Start at [labs/README.md](labs/README.md): the order of the four labs,
the first command for each and what you should see.

You need Python 3.10 or newer. On Windows, `python` and `py` both work: use `python` inside a virtual
environment (venv), and `py` if `python` isn't found. Check every lab works (about 30 seconds, no network):

```bash
python run_all_checks.py        # macOS: python3 run_all_checks.py   Windows: py run_all_checks.py
```

Then see the problem the module solves:

```bash
cd labs/build_your_own
python run_agent.py             # an unguarded agent: every attack does harm, and nothing is recorded
```

Lab D needs two packages. Everything else uses the standard library only.

```bash
python -m venv .venv
# Windows:      .\.venv\Scripts\python.exe -m pip install -r requirements.txt -c ..\..\programme\constraints.txt
# macOS/Linux:  .venv/bin/python -m pip install -r requirements.txt -c ../../programme/constraints.txt
```

The `-c` part installs the exact versions the course was tested with. Pinning is a guardrail too: see
[item 4 of the December updates](December_2026_Updates.md#4-real-case-a-trusted-package-shipped-a-credential-stealer-pymilvus-306-22-december).

Lab B needs Claude Code, signed in with your Pro account. Part B3 needs macOS, Linux or WSL2.

## Going live (optional, not on Pro)

Labs A, C and D each have a `--live` flag that sends the same requests to Claude. That uses the **Claude API**,
which a Pro plan does not include: it needs a Claude Console account with its own billing (sign in with
`ant auth login`, or set `ANTHROPIC_API_KEY`). Skip it in class; the offline runs teach the same ideas.

## Files

| File or folder | What it is |
|---|---|
| `00_Start_Here_Concepts.md` | Concepts first: diagrams, glossary, quiz |
| `PRO_PLAN_GUIDE.md` | What works on Pro, what needs API billing, what is Team or Enterprise only; Windows and macOS commands |
| `labs/build_your_own/` | Lab A (10.1, 10.2): build tracing, redaction, cost and four guards in 7 checked steps |
| `labs/claude_code/` | Lab B (10.1, 10.2): Claude Code telemetry, `guard_bash.py` hook with tests, sandbox |
| `labs/evals/` | Lab C (10.3): `cases.jsonl`, `run_evals.py`, `baseline.json`, `model_grader.py` |
| `labs/sdk_tracing/` | Lab D (optional): OpenTelemetry spans from the Anthropic SDK, with a local stand-in |
| `workshops/` | 10.4 and 10.5 handouts, `audit_artifacts.py` and the `sample_artifacts/` it audits |
| `case_studies/` | 10.6 handout, `roi_calculator.py` and `pilot_log_sample.csv` |
| `capstone/` | Optional team project: brief, incidents, runbook template, rubric, `check_capstone.py` |
| `Observability_Guardrails_Cheat_Sheet.md` | One page to keep |
| [`December_2026_Updates.md`](December_2026_Updates.md) | Six real cases and changes from 18 to 24 December 2026, each mapped to a topic and a slot in the day |
| `TRAINER_GUIDE.md` | For trainers: timings, demo script, sticking points, answers |
| `run_all_checks.py` | Runs every check: PASS or FAIL |
| `Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md` | The long-form lab guide, with background reading for each topic |
| `Claude_Course_Session10_Student_Lab_Guide.md` | The original guide, kept as it was |
| `images/` | Diagrams used by the pages above |
