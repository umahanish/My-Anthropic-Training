# Module 10 on a Claude Pro plan

Students on this course have a **Claude Pro** plan, not Team or Enterprise. This page says what works, what
needs separate API billing, and what only an organisation plan has, with a Pro-friendly path for each.

Checked against Anthropic's documentation on 19 December 2026. Plans change: check the linked pages when you
prepare a class.

## The short version

- **Everything in this module can be done on Pro, or with no plan at all.** Labs A, C, D, the workshops, the
  case studies and the capstone run offline with Python.
- **Claude Code is included in Pro**, so Lab B (telemetry, hooks, sandbox) works with your Pro login
  ([What is the Pro plan?](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan)).
- **Pro does not include API usage.** "The Pro plan does not include API usage through the Claude Console." The
  optional `--live` flags call the API, so they need a Claude Console account with its own billing. Skip them
  on Pro; the offline runs teach the same thing.
- **Organisation dashboards are Team, Enterprise or Console only.** On Pro, you collect the numbers yourself
  (Topic 10.6 shows how).

## Part by part

| Part | Topic | On Pro | Needs API billing | Team or Enterprise only |
|---|---|---|---|---|
| Concepts page | 10.1 to 10.3 | Yes | No | No |
| Lab A: build tracing and guards | 10.1, 10.2 | Yes, offline | Only `--live` | No |
| Lab B1: Claude Code telemetry | 10.1 | Yes | No | No |
| Lab B2: guard hook and audit log | 10.2 | Yes | No | No |
| Lab B3: Bash sandbox | 10.2 | Yes, on macOS, Linux or WSL2 | No | No |
| Lab C: evals and a CI gate | 10.3 | Yes, offline | Only `--live` | No |
| Lab D: SDK tracing | 10.1 | Yes, offline (a local stand-in answers) | Only `--live` | No |
| Lab 7.3: jailbreak red team (optional) | 10.2 | Yes: scripts with `--mock`, by-hand attacks in a claude.ai Project | `--show` without `--mock` | No |
| Workshop 10.4: maintaining artifacts | 10.4 | Yes, offline | No | No |
| Workshop 10.5: operating model | 10.5 | Yes, paper only | No | No |
| Case studies 10.6: ROI and sign-off | 10.6 | Yes, offline | No | No |
| Capstone | All | Yes, offline | No | No |

## Things to know when you use Claude Code on Pro

| Topic | What the docs say | What it means for the labs |
|---|---|---|
| Telemetry | "OpenTelemetry export works on every setup" ([Costs](https://code.claude.com/docs/en/costs)) | Lab B1 works on Pro. Use the console exporter; no backend needed |
| The cost number | `/usage` says: "On Pro, Max, and Ultra, the `Estimated cost` figure isn't your bill" ([Costs](https://code.claude.com/docs/en/costs)). The cost in telemetry events is described as "Estimated cost in USD" ([Monitoring](https://code.claude.com/docs/en/monitoring-usage)) | Treat `claude_code.cost.usage` as "what this would cost at API list prices". You pay a flat subscription on Pro |
| Traces | Basic traces need `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1` and `OTEL_TRACES_EXPORTER`. "Detailed beta tracing" is a separate setting, and in interactive sessions it "requires your organization to be allowlisted" ([Monitoring](https://code.claude.com/docs/en/monitoring-usage)) | The lab uses basic traces only, which need no allowlist. Hook spans need detailed tracing, so don't expect them on Pro |
| Sandbox | Runs on macOS, Linux and WSL2. "On Windows, run Claude Code in WSL2 to use it." ([Sandboxing](https://code.claude.com/docs/en/sandboxing)) | Windows students do B3 in WSL2, or watch the trainer's demo and do the myth-busting table |
| Your own usage | `/usage` shows plan usage bars, activity, and which skills, subagents and MCP servers used your plan. `/insights` writes a report on how you work, on any plan ([Costs](https://code.claude.com/docs/en/costs)) | Good inputs for workshop 10.4 (what is expensive) and case study 10.6 (your own adoption) |
| Usage limits | Subscription plans have usage limits; usage credits let you keep working past them ([Costs](https://code.claude.com/docs/en/costs)) | A full class running Claude Code at the same time can hit limits. Keep prompts in Lab B small |

## What only organisation plans have, and the Pro-friendly path

| Feature | Who has it | Pro-friendly path in this module |
|---|---|---|
| Claude Code analytics dashboard (active users, sessions, lines accepted, PRs with Claude Code) | Team and Enterprise at claude.ai; Console customers have their own version ([Analytics](https://code.claude.com/docs/en/analytics)) | A pilot log (`case_studies/pilot_log_sample.csv`) and the ROI calculator |
| Enterprise Analytics API | Enterprise only; "not available on the Teams plan" ([Analytics](https://code.claude.com/docs/en/analytics)) | Telemetry from Lab B1 into a collector you run |
| Spend reports and organisation spend limits | Team and Enterprise (claude.ai), Console (workspaces) ([Costs](https://code.claude.com/docs/en/costs)) | `/usage` for your own usage; the cost lines in the ROI calculator |
| Server-managed settings pushed from the claude.ai admin console | Team and Enterprise ([Managed settings](https://code.claude.com/docs/en/managed-settings)) | Project `.claude/settings.json` and hooks (Lab B2). Trainers can explain managed settings as the company-wide version of the same file |

## Windows and macOS command cheat sheet

| Task | macOS or Linux | Windows (PowerShell) |
|---|---|---|
| Run Python | `python3 script.py` | `python script.py` or `py script.py` |
| Make a virtual environment | `python3 -m venv .venv` | `python -m venv .venv` |
| Install Lab D packages | `.venv/bin/python -m pip install -r requirements.txt -c ../../programme/constraints.txt` | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c ..\..\programme\constraints.txt` |
| Set a variable for this terminal | `export OTEL_LOG_USER_PROMPTS=1` | `$env:OTEL_LOG_USER_PROMPTS="1"` |
| Turn on Lab B telemetry | `source labs/claude_code/otel_console.sh` | `. .\labs\claude_code\otel_console.ps1` |
| Copy the hook settings | `cp settings.example.json .claude/settings.json` | `copy settings.windows.example.json .claude\settings.json` |
| Check every lab works | `python3 run_all_checks.py` | `python run_all_checks.py` |
