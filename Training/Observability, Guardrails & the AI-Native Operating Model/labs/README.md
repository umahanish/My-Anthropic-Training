# Module 10 labs: start here

Four labs, done in this order. Each lab has its own folder and its own README with the full steps.
This page tells you where to start, what to type first and what you should see, so you never have to
guess.

| Order | Lab | Folder | Topic | Time | You need |
|---|---|---|---|---|---|
| 1 | **Lab A:** build tracing and guards for an agent | [`build_your_own/`](build_your_own/README.md) | 10.1, 10.2 | 75 to 90 min | Python 3.10+ only |
| 2 | **Lab B:** observe and guard Claude Code itself | [`claude_code/`](claude_code/README.md) | 10.1, 10.2 | 60 min | Claude Code signed in with Pro; B3 needs macOS, Linux or WSL2 |
| 3 | **Lab C:** evals that gate every change | [`evals/`](evals/README.md) | 10.3 | 40 min | Python 3.10+, and Lab A's folder next to it |
| 4 | **Lab D (optional):** tracing with the Anthropic SDK | [`sdk_tracing/`](sdk_tracing/README.md) | 10.1 | 20 min | Two packages from `requirements.txt` |

No API key is needed for any of them. `--live` flags exist but need a Claude Console account, which Pro
doesn't include: skip them in class.

## Before you start (2 minutes)

Open a terminal in the module folder. Keep the quotes: the folder name has spaces, a comma and an `&`.

```powershell
# Windows (PowerShell)
cd "Training\Observability, Guardrails & the AI-Native Operating Model"
```
```bash
# macOS or Linux
cd "Training/Observability, Guardrails & the AI-Native Operating Model"
```

Run `python --version` (3.10 or later). On Windows, `python` and `py` both work: use `python` inside a
virtual environment (venv) or whenever `python --version` prints a version, and `py` if `python` isn't
found. On macOS, type `python3`. Every command below says `python`: type what works on your machine.

## Lab A: your first 10 minutes

```bash
cd labs/build_your_own
python run_agent.py          # step 0: the unguarded agent. Every attack does harm. That's the point.
python check_step.py         # your progress: all seven steps show TODO at the start
```

`TODO` means "not written yet". At the start, that's **correct**, not an error. The checker then names the
next step and the exact line in `my_ops.py`:

```text
Lab A checker (Python 3.12.4)
Lab A progress   (my_ops.py)
  TODO  STEP 1  Tracer.span   nested spans in traces.jsonl
  ...
Next step to work on:
TODO  STEP 1 (Tracer.span): not written yet. That's normal before you start this step.
      Do this: open my_ops.py, go to line 44 (marked # STARTER LINE), replace that line with your code, save.
```

The loop for every step:

1. Open `my_ops.py` at the line the checker names. Read the `STEP` comment and the docstring above it.
2. Keep the `def` (or `class`) line and the docstring. Replace the line marked `# STARTER LINE` with your code.
3. Save, then run `python check_step.py 1` (the step's number). `PASS` means move on. `FAIL` says what it
   tried and gives a `Fix:` line.
4. When all seven pass, run `python check_step.py all`, then `python run_agent.py` again and compare.

## What the checker's words mean

| You see | It means | Do this |
|---|---|---|
| `PASS` | The step works | Run the next step's check |
| `TODO` | The step still has its `# STARTER LINE` | Replace that line with your code |
| `FAIL ... Fix:` | The step runs but does the wrong thing | Follow the `Fix:` line, save, check again |
| `... is missing from my_ops.py` | The `def` line was deleted or has a `#` in front | Put it back; only the starter line goes |
| `Python can't read my_ops.py ... (line N)` | A typo Python can't read (a missing `:`, a bracket, the spaces at the start of a line) | Fix that line first |
| Nothing at all, not even `Lab A checker` | The command didn't run Python | `python --version`; use `py`, or activate your venv |

## Labs B, C and D: the first command

| Lab | First command | What you should see |
|---|---|---|
| B | `cd labs/claude_code`, then `python test_hook.py` (part B2, no Claude Code needed) | Every hook test passes. Part B1 starts with `source otel_console.sh` (PowerShell: `. .\otel_console.ps1`) before `claude` |
| C | `cd labs/evals`, then `python run_evals.py --save-baseline` | A table of cases with pass@1, pass@3 and pass^3. Then `--gate` prints `GATE: PASS` |
| D | Install the two packages (see the [module README](../README.md#quick-start)), then follow [`sdk_tracing/README.md`](sdk_tracing/README.md) | `anthropic.messages.create` nested under `answer_question` |

Trainers: `python run_all_checks.py` from the module folder checks every lab before class.
