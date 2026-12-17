# Module 6: Model Context Protocol (MCP)

Follow the four parts in order:

| Part | Start with | Time |
|---|---|---|
| **A. Concepts** | [`00_Start_Here_MCP_Concepts.md`](00_Start_Here_MCP_Concepts.md): MCP in plain language, diagrams, quiz | 30 min |
| **B. Build** | [`build_your_own/README.md`](build_your_own/README.md): write your own server in 6 checked steps | 75 min |
| **C. Test and connect** | [`Claude_Course_Session6_Student_Lab_Guide_2026_Claude.md`](Claude_Course_Session6_Student_Lab_Guide_2026_Claude.md): Inspector, HTTP, testing by URL, Claude Code, connectors (Jupyter: [`MCP_Labs_Notebook.ipynb`](MCP_Labs_Notebook.ipynb)) | 1.5 h of 🟢 labs, 2.5 h with every 🔵 lab |
| **D. Apply** | [`capstone/README.md`](capstone/README.md): an MCP server for your own IT work, with a rubric | 60-90 min |

**New, the quickest start:** [`quick_lab/README.md`](quick_lab/README.md): one command starts a server and opens a test page at a local URL; then test it completely in memory, by URL and with Claude. Two scenarios: contracts (last week's RAG search as a tool) and a travel assistant. About 1.5 h with the security block.

Also: [`MCP_Cheat_Sheet.md`](MCP_Cheat_Sheet.md) (one page) and, for trainers, [`TRAINER_GUIDE.md`](TRAINER_GUIDE.md) (timings, demo script, sticking points, assessment).

## Quick start
```bash
python -m venv .venv
# Windows: .\.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux: .venv/bin/python -m pip install -r requirements.txt
python run_all_checks.py          # every lab, PASS/FAIL, no API key needed
```

## Test a server by URL
```bash
python contract_server.py --http                 # terminal 1: serves http://127.0.0.1:8000/mcp
python check_mcp_url.py http://127.0.0.1:8000/mcp # terminal 2: PASS/FAIL with the fix for each failure
```
`check_mcp_url.py` works against any MCP server URL. The guide's Section 6 covers the Inspector, Claude Code and Claude.ai connectors, plus a troubleshooting table.

## Files
| File | What it is |
|---|---|
| `contract_server.py` | The lab server (stdio by default; `--http`, `--port`, `--allow-host`) |
| `test_tool.py`, `test_resource.py`, `list_all.py` | In-memory tests (Labs 2-4) |
| `http_client.py` | Client that calls the server by URL (Lab 5.2) |
| `check_mcp_url.py` | URL tester and diagnoser (Lab 6.1) |
| `sampling_client.py` | MRTR guard pattern, the replacement for `ctx.sample()` (Lab 7.2) |
| `MCP_Labs_Notebook.ipynb` | Notebook version: starts the server as a separate process, uses `await` |
| `url_drills.py` | Lab 6.5: five mystery URLs to diagnose (`--answers` for trainers) |
| `build_your_own/` | Part B: `my_server.py` starter, `check_step.py` checker, `my_server_solution.py`, `contract_data.py` |
| `capstone/` | Part D: brief, rubric, `it_helpdesk_server.py` example and its test |
| `run_all_checks.py` | Trainer pre-flight (`--inspector` adds the MCP Inspector CLI checks) |
| `mcp-vs-code-mode/` | Separate demo: classic MCP vs Code Mode (needs an API key) |
| `quick_lab/` | One-command servers with a browser test page (contracts with RAG search, travel assistant), `test_server.py`, `agent_call.py` |
| `Claude_Course_Session6_Student_Lab_Guide.md`, `..._v1.md` | Older guides for FastMCP 3, kept for reference |
