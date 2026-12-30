# Architecture lab: agent patterns on real MCP servers

Three architectures and their failure handling, built on the two Module 6 quick-lab servers and reached
**by URL**: the contracts server (last week's RAG search as an MCP tool) and the travel assistant server.
Every part runs offline with `--mock`, ends with a CHECKPOINT line, and runs live with your API key.

| Part | Pattern | What the agent decides | Checkpoint |
|---|---|---|---|
| 1 | Single agent with tools | RAG search or a calculation, per question | each question used the right tool |
| 2 | Planner and workers | the plan (one worker per vendor), run in parallel, then combined | the 4 auto-renewing contracts, deadlines match the tool |
| 3 | Orchestrator and specialists | which specialist (contracts or travel) gets the request | right specialist, answer matches its tools |
| 4 | Failure handling | retries on timeouts, a person approves the write, a budget stops a rogue agent | notice sent only with approval; rogue stopped |

## Setup (5 minutes)

```bash
cd "Training/Agentic Systems & Workflow Architecture"
python -m venv .venv
# Windows:      .\.venv\Scripts\python.exe -m pip install --upgrade "pip>=26.2.2"
# macOS/Linux:  .venv/bin/python -m pip install --upgrade "pip>=26.2.2"
# Windows:      .\.venv\Scripts\python.exe -m pip install -r mcp_agent_lab/requirements.txt
# macOS/Linux:  .venv/bin/python -m pip install -r mcp_agent_lab/requirements.txt
```
The two `--upgrade "pip>=26.2.2"` lines come first because `python -m venv` copies the pip that came with your
Python, and older copies have known security holes (pip before 26.2.2 ships compromised certificates).
Check with `python -m pip --version`: it should say 26.2.2 or later.

Mock runs start any missing local servers automatically and stop only the servers they started when the lab exits.
For live runs, start both servers in separate terminals (venv active):
```bash
cd Training/MCP/quick_lab
python mcp_lab.py --no-browser                 # contracts: http://127.0.0.1:8000/mcp
python travel_lab.py --no-browser --port 8001  # travel:    http://127.0.0.1:8001/mcp
```
If a server prints another port, pass its URL with `--contracts-url` or `--travel-url`.

**Checkpoint 0:** both banners show an MCP URL. Then, in a third terminal, `cd mcp_agent_lab`.

## Part 1: single agent with tools (20 min)

```bash
python architecture_lab.py --part 1 --mock
```
Expected:
```
Q: Which vendor provides endpoint security and vulnerability scanning?
  [agent] search_contracts({"query": "endpoint security vulnerability scanning"}) -> [{"vendor":"BrightPath ...
A: BrightPath Security Solutions provides it (Contract_BrightPath_Security.docx).
   chose ['search_contracts']; expected search_contracts

Q: How many days are left to give notice on the BrightPath contract?
  [agent] notice_deadline({"vendor_name": "BrightPath"}) -> {"vendor":"BrightPath Security Solutions","deadline":"2026-08-26","days_left":25 ...
A: 25 days: the BrightPath notice deadline is 2026-08-26.

CHECKPOINT each question used the right tool and matches the data: yes
```
Then run it live (drop `--mock`). Discuss: the tool descriptions are the only thing Claude reads to choose.
Open `mcp_lab.py` and find them.

## Part 2: planner and workers (25 min)

```bash
python architecture_lab.py --part 2 --mock
```
Expected: `Plan: 4 workers -> ['Nimbus Cloud Services', 'BrightPath Security Solutions', 'Vertex Networking Group',
'Alderwood Office Supplies']`, eight tool calls from four workers that run at the same time, then a table:

```
Vendor | Deadline | Days left | Risk | Provides
Nimbus Cloud Services | 2026-08-26 | 25 | HIGH | Provides primary cloud infrastructure hosting ...
BrightPath Security Solutions | 2026-08-26 | 25 | HIGH | Provides endpoint security tooling ...
Vertex Networking Group | 2026-09-06 | 36 | MEDIUM | Provides managed WAN circuits ...
Alderwood Office Supplies | 2026-10-16 | 76 | LOW | Supplies IT peripherals, cabling, and consumables ...

CHECKPOINT the plan covered the 4 auto-renewing contracts and every deadline matches the tool: yes
```
The planner and workers use the cheaper model (`FAST`); only the synthesizer uses `SMART`. Fixed-Term Consulting
is left out because it does not auto-renew. Discuss: what does the code check that the planner can't get wrong?

## Part 3: orchestrator hands off to specialists (25 min)

```bash
python architecture_lab.py --part 3 --mock
```
Expected: `router -> travel` for the DW220 question (flight, weather, currency chained: delayed 55 minutes,
London, 300 QAR is 60.99 GBP) and `router -> contracts` for Alderwood (notice by 2026-10-16). Each specialist
sees only its own server's tools. Discuss: what happens if the router answers a third word? (Read the code.)

## Part 4: failure handling (25 min)

```bash
python architecture_lab.py --part 4 --mock                # you approve or decline at the keyboard
python architecture_lab.py --part 4 --mock --approve no   # declined: the agent must not retry
python architecture_lab.py --part 4 --mock --rogue        # a looping agent, stopped by the tool-call budget
```
Expected: `retry 1/2: notice_deadline timed out (simulated)`, then the approval prompt. Approved: `Outbox:
['Nimbus Cloud Services']`. Declined: `Outbox: empty` and an answer that says it was declined. Rogue: eight
calls, then `STOPPED: more than 8 tool calls. The agent is looping.` The rogue is always simulated, because a
real model won't misbehave on demand.

Nothing is ever really sent: the notice tool only adds to a list.

**Try:** `--max-tool-calls 4`, `--max-steps 2`, `--flaky` with `--rogue`. Which limit stops it first, and why do
you need both a step limit and an action budget?

## Design review (30 min, teams of 2 or 3)

Each team picks one request and defends its design in 3 minutes, then takes 2 minutes of questions:

1. "Every morning, list contracts with a deadline in the next 30 days and draft the notices."
2. "A traveller asks about their flight, the weather and money, in any order, in one message."
3. "Answer any question about any of our 200 contracts."

Answer on one slide or whiteboard: which pattern (single agent, planner and workers, or orchestrator and
specialists) and why not the simpler one; which tools and which MCP server each agent sees; where a person
approves; what limits stop a loop; what you do when a tool times out; how you would test it offline.

## Check everything (trainers)

```bash
python check_lab.py           # starts both servers itself, runs every part in --mock, PASS/FAIL
python check_lab.py --wire    # same runs through the real Anthropic SDK and a local request checker
```
`--wire` needs `pip install anthropic` but no key and no network. Both run in `../run_all_checks.py`.
