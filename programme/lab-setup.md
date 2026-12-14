# Lab setup

Send this page to learners with the joining instructions, at least one week before Day 1. Most lost
lab time in corporate courses comes from setup on locked-down laptops, so ask every learner to finish
the smoke test below before the course and reply with the output.

## What each module needs

| Module | Claude account | API credentials | Python packages | Other |
|---|---|---|---|---|
| 1 AI Fluency | Yes | No | None | None |
| 2 Platform Mastery | Yes; a paid plan for Cowork and the Code tab, and an organisation plan for enterprise search (see the access checklist in the [facilitator guide](../Training/Claude-Platform-Mastery/Claude_Course_Session2_Facilitator_Guide.md)) | No | None | Claude Desktop, Claude in Chrome, Microsoft 365 add-in for the Module 6 labs of the session |
| 3 Prompting & evals | Optional | Yes, or `--mock` | `Training/Python-Labs-2026/requirements.txt` | None |
| 4 Claude API | Optional | Yes, or `--mock` | Same | `curl` for Lab 1.2 |
| 5 RAG | Optional | Yes, or `--mock`; Voyage AI key for embedding stretch labs | Same | None |
| 6 MCP | Optional | Only for the optional `--claude` run | `Training/MCP/requirements.txt` | Node 18+ for the MCP Inspector |
| 7 Claude Code | Yes, signed in to Claude Code | Lab 6.2 only | `Training/Claude-code/lab-repo` requirements (pytest) | Claude Code installed; a GitHub repo you admin for Lab 6.3 (optional) |
| 8 Agents | Optional | Yes, or the labs' offline mode (see the module README) | `Training/Agentic Systems & Workflow Architecture/requirements.txt` | Managed Agents access for Lab 8 |
| 9 Enterprise | Team or Enterprise for Lab 3.1 | Lab 1 | None beyond Python | None |
| 10 Observability | Optional | Yes for live tracing | `Training/Observability, Guardrails & the AI-Native Operating Model/requirements.txt` | Ollama for Lab 7.3 (optional) |

## Software

- Python 3.10 or newer (the checks were last run on 3.12 and 3.13)
- Git
- Node.js 18 or newer (Module 6 Inspector, Module 7)
- Claude Code (Module 7)
- VS Code or another editor

## Python environment

Use one virtual environment for the course.

```bash
git clone https://github.com/umahanish/My-Anthropic-Training.git
cd My-Anthropic-Training
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1
python -m pip install -r Training/Python-Labs-2026/requirements.txt -c programme/constraints.txt
```

Install a module's own `requirements.txt` the same way, with `-c programme/constraints.txt`, when you
reach that module. The constraints file pins the versions the checks were last run with, so a cohort
that installs months later gets the same behaviour.

## Credentials

1. **Preferred on a learner's own machine:** sign in with `ant auth login` (the Anthropic CLI). It opens a
   browser, stores a profile, and the SDK picks it up with no key in any file.
2. **Otherwise:** put `ANTHROPIC_API_KEY=...` in a `.env` file in the folder you run from. `.env` is in
   `.gitignore`; never commit it.

For a cohort, create one Console workspace with a spend limit, and one key per learner so you can revoke
them after the course.

## Smoke test

```bash
cd Training/Python-Labs-2026
python lab03_eval_harness.py --mock
```

It should print a pass-rate table without any credentials. Then, with credentials:

```bash
python lab03_eval_harness.py
```

## Offline mode

When keys are late or the network blocks the API, every lab in `Training/Python-Labs-2026` runs with
`--mock` (or `LAB_MOCK=1`), the MCP labs run with `--test` and need no key, and Modules 6 to 10 have
`run_all_checks.py` that run offline. Learners can study the full code path and switch to live calls
once access works.

## Corporate networks

- **TLS inspection proxy:** if Python fails with `CERTIFICATE_VERIFY_FAILED`, ask IT for the corporate
  root certificate and set `SSL_CERT_FILE` (and `REQUESTS_CA_BUNDLE`) to its path. Don't turn off
  verification.
- **Proxy:** set `HTTPS_PROXY` before installing packages and running labs.
- **Allow-list:** `api.anthropic.com`, `claude.ai`, `pypi.org`, `files.pythonhosted.org`, `github.com`,
  `registry.npmjs.org` and, for Module 5 stretch labs, `api.voyageai.com`.
- **No admin rights:** Python from the Microsoft Store or `pyenv-win` installs per user; Claude Code
  installs per user.

## Trainer checks the day before

```bash
python programme/run_all_checks.py
```

Then run one live lab per module with a cohort key.
