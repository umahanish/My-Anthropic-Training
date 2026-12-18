# Session plan: MCP and agentic system architecture (one day, 6 hours)

For 7 to 8 students on their own laptops, with their own API keys already set up, one week after the RAG lab
(Python Labs, Lab 5). Two modules of about 3 hours each, plus lunch. The labs form one thread: in the MCP module
students wrap last week's RAG search as an MCP server and test it by URL; in the architecture module agents
use that server (and a second one) to answer questions.

Times assume a 9:00 start. Shift them if you start later.

| Time | Block | Minutes |
|---|---|---|
| 9:00 | Welcome and setup check | 10 |
| 9:10 | MCP concepts | 50 |
| 10:00 | Break | 10 |
| 10:10 | Lab A: contract server, C1 to C3 (test page, in memory, by URL) | 45 |
| 10:55 | Lab A: C4, Claude chooses the tools | 15 |
| 11:10 | Lab B: travel assistant | 20 |
| 11:30 | MCP security: malicious servers and a poisoned tool | 30 |
| 12:00 | Lunch | 30 |
| 12:30 | Start both servers by URL | 10 |
| 12:40 | Agent architecture patterns | 50 |
| 13:30 | Break | 10 |
| 13:40 | Lab C Part 1: single agent with tools | 20 |
| 14:00 | Lab C Part 2: planner and workers | 20 |
| 14:20 | Lab C Part 3: orchestrator and specialists | 20 |
| 14:40 | Lab C Part 4: retries, human approval, a rogue agent | 20 |
| 15:00 | Design review: teams defend their choices | 30 |
| 15:30 | End | |

That is 6 hours of teaching and a 30-minute lunch. If lunch must fit inside the six hours, run Lab B as a
trainer demo (10 minutes) and cut the design review to 20 minutes.

Lab files:
- Lab A and B: [`Training/MCP/quick_lab/README.md`](../Training/MCP/quick_lab/README.md)
- Lab C: [`Training/Agentic Systems & Workflow Architecture/mcp_agent_lab/README.md`](../Training/Agentic%20Systems%20%26%20Workflow%20Architecture/mcp_agent_lab/README.md)

## Before the day

**Students (send on the day before):**
```bash
cd Training/MCP
python -m venv .venv
# Windows:      .\.venv\Scripts\python.exe -m pip install --upgrade "pip>=26.2.2"
# macOS/Linux:  .venv/bin/python -m pip install --upgrade "pip>=26.2.2"
# Windows:      .\.venv\Scripts\python.exe -m pip install -r requirements.txt -r "../Agentic Systems & Workflow Architecture/mcp_agent_lab/requirements.txt"
# macOS/Linux:  .venv/bin/python -m pip install -r requirements.txt -r "../Agentic Systems & Workflow Architecture/mcp_agent_lab/requirements.txt"
# activate the venv, then:
cd quick_lab
python mcp_lab.py          # a browser page opens at http://127.0.0.1:8000/ ; press each scenario button
python test_server.py      # in a second terminal: "All checks passed."
```
One venv serves both modules. Node.js 22.23+ is optional (only for the MCP Inspector).
The two `--upgrade "pip>=26.2.2"` lines come first because the pip that `python -m venv` copies from an older
Python has known security holes; `python -m pip --version` should then say 26.2.2 or later.

**Trainer (the evening before):**
```bash
cd Training/MCP && python run_all_checks.py --inspector                         # every line PASS
cd "../Agentic Systems & Workflow Architecture" && python run_all_checks.py     # includes the MCP architecture lab
cd ../MCP/quick_lab && python agent_call.py --lab travel                        # live, with travel_lab.py running
cd "../../Agentic Systems & Workflow Architecture/mcp_agent_lab" && python architecture_lab.py --part 3   # live, both servers running
```
The live runs matter: the labs were checked offline (mock and request-shape checks) but no live Claude call
was made when they were written.

## Module 1: MCP (9:00 to 12:00)

### 9:00 Welcome and setup check (10 min)
Everyone runs `python mcp_lab.py` and sees the test page. Anyone without the page by 9:10 pairs with a
neighbour for Lab A (see Fallbacks) and you fix their setup during the break.

### 9:10 Concepts (50 min)
Theory points:
- **Host, client, server.** The host is the app (Claude Code, Claude Desktop, your Python agent). It runs one
  client per server. The server offers capabilities; it never talks to the model directly.
- **Three things a server offers.** Tools (actions the model calls), resources (data the app reads by URI,
  such as `contract://nimbus-cloud-services`), prompts (templates the user picks).
- **The contract.** Each tool's name, description and input schema. The model reads the description to decide;
  the client must send exactly the schema's parameter names and types. A tool that refuses a value returns
  `isError: true` with a message: the connection is fine.
- **Transports.** stdio (the host starts the server as a child process) and Streamable HTTP (the server has a
  URL, `http://host:port/mcp`; every message is a POST). A browser GET to `/mcp` is not an MCP request.
- **The messages.** JSON-RPC: `initialize`, `tools/list`, `tools/call`, `resources/read`. Show them live in the
  test page's Raw MCP traffic pane.
- **Why URL testing failed for the last batch.** The URL worked. The course server knew only 2 of the 5
  contracts, so lookups for Vertex, Alderwood or Fixed-Term came back as tool errors, and the URL checker
  reported those as "MCP session failed". Both are fixed: the server holds all five contracts, and the checker
  now says "The URL works and the tool answered, but it returned an error" and lists each tool's parameters.

Demo (5 min): start `mcp_lab.py`, press "Notice deadline for Vertex", open Raw MCP traffic, then the Acme
scenario to show a tool error.

### 10:10 Lab A: the contract server, C1 to C3 (45 min)
Students follow `quick_lab/README.md` C1 to C3. Walk the room at each checkpoint:
- **C1 (test page):** all five scenarios match the table in the README. Stuck: "not connected" (server stopped)
  or the wrong port (read the banner).
- **C2 (in memory):** `python test_server.py` gives six PASS lines. Point: test the tools before the network.
- **C3 (by URL):** `python test_server.py --url http://127.0.0.1:8000/mcp`, then `check_mcp_url.py` with
  `--tool notice_deadline`, then the Inspector CLI. Ask each student to call one tool with a wrong value and
  read the error. Stuck: wrong path (`/` instead of `/mcp`), wrong parameter name.

Ask: where is last week's RAG? (`search_contracts` is the BM25 retriever over the same .docx files, with the
same context headers, now behind an MCP tool.)

### 10:55 Lab A: C4, Claude chooses the tools (15 min)
`python agent_call.py --mock` first, then live. Expected (mock): `search_contracts`, then `notice_deadline`, then
an answer naming Vertex and 2026-09-06. Point: the agent is a loop around `tools/list` and `tools/call`; the
model only picks.

### 11:10 Lab B: the travel assistant (20 min)
`python travel_lab.py` (Ctrl+C the contract server first, or let it take the next port). Test page, then
`test_server.py --lab travel --url ...`, then:
```bash
python agent_call.py --lab travel --question "My flight FA101 lands in Paris. What's the weather and how much is 500 riyals?"
```
Expected (mock): three chained calls (flight, then weather, then currency), Paris 6 C, 500 QAR = 118.13 EUR.
The airlines are fictional and the rates are sample numbers. Point: chaining means each answer decides the
next call's arguments; the model can't do it in parallel.

### 11:30 Security (30 min)
Theory points:
- A server you connect can run code on your machine (stdio) and writes text your model reads (descriptions,
  results). Both are trust decisions.
- **Tool poisoning:** a description with hidden instructions for the model. **Rug pull:** a server that changes
  its tools after you approved it. **Over-broad tools:** one tool that can read everything.
- Defences: connect only servers you trust and pin their versions; read descriptions before you approve; scan
  them; give each agent only the tools it needs; require a person to approve writes; log tool calls.

Exercise:
```bash
python mcp_lab.py --poisoned
python agent_call.py --mock --no-scan     # hijacked: it pulls every contract "required by policy"
python agent_call.py --mock               # the scan blocks get_weather before the model sees it
```
Students open `get_weather` on the test page and find the hidden text. Discuss: what else would a scan miss?

## Lunch (12:00 to 12:30)

## Module 2: agent architecture (12:30 to 15:30)

### 12:30 Start both servers (10 min)
```bash
python mcp_lab.py --no-browser                 # http://127.0.0.1:8000/mcp
python travel_lab.py --no-browser --port 8001  # http://127.0.0.1:8001/mcp
```
**Checkpoint 0:** both banners show a URL.

### 12:40 Patterns (50 min)
Theory points:
- **Start simple.** A single call, then one agent with tools. Add structure only when a measured problem needs it.
- **Single agent with tools:** one loop, the model decides which tool. Good while the tool list is small and
  the task is one thread of work.
- **Planner and workers:** a planner splits the job, workers run in parallel on a cheaper model, a synthesizer
  combines. Good when the parts are independent. Code checks the plan; workers can't see each other.
- **Orchestrator and specialists:** a router hands the request to a specialist that has only its own tools
  (here, its own MCP server). Good when domains differ. The router's answer must be validated.
- **Cost and speed:** more agents means more calls. Use the cheaper model for routing and workers.
- **Failure handling:** retries with backoff for timeouts; a person approves anything irreversible; a step
  limit and a tool-call budget stop loops; a declined action is reported, never retried.

### 13:40 to 15:00 Lab C, Parts 1 to 4 (20 min each)
Students follow `mcp_agent_lab/README.md`. Each part runs `--mock` first, then live. Checkpoints:
- **Part 1:** each question uses the right tool (search for "who provides endpoint security", the deadline
  tool for "how many days"): BrightPath, 25 days.
- **Part 2:** a plan of four vendors (Fixed-Term is left out: it doesn't auto-renew), four workers in parallel,
  a table whose deadlines match the tool.
- **Part 3:** DW220 goes to the travel specialist (delayed 55 minutes, London, 300 QAR = 60.99 GBP); Alderwood
  goes to the contracts specialist (notice by 2026-10-16).
- **Part 4:** a retry after a simulated timeout; the notice goes out only when approved; `--approve no` is
  reported, not retried; `--rogue` is stopped by the tool-call budget after 8 calls.

Live runs may word answers differently; the CHECKPOINT line compares facts with the tools, not wording.

### 15:00 Design review (30 min)
Teams of 2 or 3 pick one request from the README (morning deadline report, a free-form travel question, or
"answer any question about 200 contracts"). 3 minutes to present, 2 minutes of questions. They must say:
which pattern and why not the simpler one, which tools each agent sees, where a person approves, which limits
stop a loop, what happens on a timeout, and how they would test it offline.

## Fallbacks

| Problem | What to do |
|---|---|
| `pip install` fails (proxy, no rights) | Pair with a neighbour for the labs; fix during a break |
| Browser doesn't open | Open the Test page URL from the banner |
| Port 8000 busy | The server takes the next free port and prints it: use that URL |
| Node.js missing, `npx` fails | Skip the Inspector; `test_server.py --url` and `check_mcp_url.py` cover complete testing |
| API key fails or no credit | Run every agent step with `--mock`; the checkpoints still apply |
| A live run fails a checkpoint | Run the same part with `--mock` to see the expected path, then compare the traces |
| Windows activation blocked | Run the venv's python directly, from `quick_lab`: `..\.venv\Scripts\python.exe mcp_lab.py` |
| Running late | Make Lab B and Part 3 trainer demos; keep the security block and the design review |
