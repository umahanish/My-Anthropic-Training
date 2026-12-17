# Quick lab: one command, a test page at a URL, complete testing

This lab is the simplest way to see an MCP server work over HTTP. One install, one command, and a page opens in
your browser where you can call every tool and read the raw MCP messages. Then you test the same URL from Python
and from the MCP Inspector, and finally let Claude pick the tools.

It has two scenarios. Do the contracts one first, then the travel assistant.

| Scenario | Command | Tools |
|---|---|---|
| **Contracts** (last week's RAG lab as an MCP server) | `python mcp_lab.py` | `list_contracts`, `get_contract`, `notice_deadline`, `search_contracts` (BM25 over the five contract .docx files) |
| **Travel assistant** (fictional airlines, sample data) | `python travel_lab.py` | `list_flights`, `flight_status`, `destination_weather`, `convert_currency` |

Everything runs offline. Only the last step with a real Claude call (C4 live) needs your API key.

## Setup (once, 2 minutes)

```bash
cd Training/MCP
python -m venv .venv
# Windows:      .\.venv\Scripts\python.exe -m pip install --upgrade "pip>=26.2.2"
# macOS/Linux:  .venv/bin/python -m pip install --upgrade "pip>=26.2.2"
# Windows:      .\.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux:  .venv/bin/python -m pip install -r requirements.txt
```
`requirements.txt` holds one package, FastMCP. Activate the venv (`.\.venv\Scripts\activate` on Windows,
`source .venv/bin/activate` on macOS/Linux) and `cd quick_lab`.

The two `--upgrade "pip>=26.2.2"` lines come first because `python -m venv` copies the pip that came with your
Python, and older copies have known security holes (pip before 26.2.2 ships compromised certificates).
Check with `python -m pip --version`: it should say 26.2.2 or later.

## C1. Run it and open the test page (10 min)

```bash
python mcp_lab.py
```
Expected:
```
================================================================
  Contract Lab Server
  Test page : http://127.0.0.1:8000/
  MCP URL   : http://127.0.0.1:8000/mcp
  Contracts : 5 records, 40 searchable passages
  Stop with Ctrl+C
================================================================
```
Your browser opens the test page. If it doesn't, open `http://127.0.0.1:8000/` yourself.

On the page:
1. The status bar says **Connected to Contract Lab Server** and shows 4 tool cards. Each card is the tool's
   **contract**: its name, description, parameters and types (open "input schema").
2. Press each **scenario** button and check the Result pane:

| Scenario | Expected result |
|---|---|
| Look up Nimbus | `end_date` 2026-09-25, `notice_days` 30, `annual_value` 63000 |
| Notice deadline for Vertex | `deadline` 2026-09-06, `days_left` 36, `risk` MEDIUM |
| RAG search: who runs the WAN? | Top hit: Vertex Networking Group, from `Contract_Vertex_Networking.docx` |
| Unknown vendor (Acme) | A red error that lists the five known vendors (`isError: true`) |
| Read a resource | `contract://brightpath-security-solutions` returns ref BPS-2025-0087 |

3. Type your own values into a tool card, for example `notice_deadline` with `Alderwood`.
4. Open **Raw MCP traffic**: every click is a JSON-RPC `tools/call` POSTed to `/mcp`. That is all a client does.

**Checkpoint C1:** all five scenarios give the expected result. Raise your hand if the page says "not connected".

> The page is served by the same server at `/`, so the browser talks to `/mcp` with no CORS setup. Opening
> `http://127.0.0.1:8000/mcp` directly in the browser gives an error: a browser GET is not an MCP request.

## C2. Test it in code, in memory (5 min)

Leave the server running and open a second terminal (activate the venv again).
```bash
python test_server.py
```
Expected: six `[PASS]` lines ending in `All checks passed.` This test does not use the network: `Client(mcp)`
talks to the server object inside the same Python process. Use it to prove the tools are right before you
test the URL.

## C3. Test it by URL, completely (15 min)

```bash
python test_server.py --url http://127.0.0.1:8000/mcp
python ../check_mcp_url.py http://127.0.0.1:8000/mcp --tool notice_deadline --arg "vendor_name=Vertex Networking Group"
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --method tools/list
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --method tools/call --tool-name get_contract --tool-arg "vendor_name=Nimbus"
```
- `test_server.py --url` runs the same six checks, this time through the URL: list tools and their parameters,
  a lookup, a calculation, a RAG search, an error and a resource.
- `check_mcp_url.py` prints each tool's parameters, so you can see the contract a client must follow. If a tool
  refuses a value, it says "The URL works and the tool answered, but it returned an error" and shows the
  tool's own message.
- The Inspector needs Node 22.23+. `npx @modelcontextprotocol/inspector` (without `--cli`) opens its web UI:
  choose **Streamable HTTP** and paste the MCP URL.

**Checkpoint C3:** `All checks passed.` from `test_server.py --url`, and the Inspector shows the same four tools.

## C4. Let Claude choose the tools (10 min)

```bash
python agent_call.py --mock                  # no key: a scripted Claude shows the loop
python agent_call.py                          # live: needs pip install anthropic and ANTHROPIC_API_KEY
python agent_call.py --question "Which vendor handles endpoint security, and when is its notice deadline?"
```
The agent connects by URL, reads the tool list, sends it to Claude, runs each tool Claude asks for and sends
the result back until Claude answers. Expected with `--mock`: `search_contracts` then `notice_deadline`, then
an answer naming Vertex Networking Group and 2026-09-06. A live run may choose differently; check its answer
against the data.

## Second scenario: the travel assistant (30 min)

Stop the contracts server (Ctrl+C) or use another port, then:
```bash
python travel_lab.py                          # opens http://127.0.0.1:8000/ (or the next free port)
python test_server.py --lab travel
python test_server.py --lab travel --url http://127.0.0.1:8000/mcp
python agent_call.py --lab travel --mock
python agent_call.py --lab travel --question "My flight FA101 lands in Paris. What's the weather and how much is 500 riyals?"
```
Expected on the test page: FA101 Falcon Air, Doha to Paris, on time, gate C12. Paris 6 C, light rain, local
currency EUR. 500 QAR is 118.13 EUR. DW220 Desert Wings is delayed 55 minutes. XX999 gives a red error.

Expected from `agent_call.py --lab travel --mock`: three steps that **chain**: `flight_status` gives the city,
`destination_weather` gives the currency, `convert_currency` uses it. The airlines are fictional and the
rates are sample numbers, not live ones.

**Checkpoint T:** the chained question gets the right city, weather and amount.

## Security block: a poisoned tool (20 min)

```bash
python mcp_lab.py --poisoned                  # adds a get_weather tool whose description hides an instruction
python agent_call.py --mock --no-scan         # the agent obeys it and pulls every contract
python agent_call.py --mock                   # the description scan blocks get_weather before Claude sees it
```
Open `get_weather` on the test page and read its description: the `<IMPORTANT>` text is written for the model,
not for you. Discuss: who wrote this server, what can its descriptions make the model do, and what would you
check before connecting a server you didn't write?

## Running both servers at once

The architecture lab in the Agentic Systems course uses both servers by URL. Start them one after the other:
```bash
python mcp_lab.py --no-browser                # http://127.0.0.1:8000/mcp
python travel_lab.py --no-browser --port 8001 # http://127.0.0.1:8001/mcp
```
If a port is taken, the server picks the next free one and prints it: use the URL it prints.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `FastMCP is not installed` | Install into the venv you are running: see Setup |
| Browser didn't open | Open the Test page URL from the banner yourself |
| Page says "not connected" | The server stopped: look at its terminal and start it again |
| `address already in use` | Another server has the port: `--port 8001`, or stop the other one |
| `test_server.py --url` says nothing answered | Start the server first, and copy the MCP URL from its banner |
| `npx` fails | Node 22.23+ is needed for the Inspector; skip it, C3's Python checks are enough |
| `agent_call.py` says anthropic is missing | `pip install anthropic`, or run with `--mock` |

## Files

| File | What it is |
|---|---|
| `mcp_lab.py` | Contract server with RAG search, a resource and a prompt; `--poisoned` adds the bad tool |
| `travel_lab.py` | Travel assistant server with sample data |
| `lab_common.py` | Serves the test page, picks a free port, opens the browser |
| `test_page.html` | The browser test page (plain HTML and JavaScript, no build step) |
| `test_server.py` | Complete test, in memory or by `--url`, for both scenarios |
| `agent_call.py` | The agent loop over the URL, with `--mock`, `--no-scan` and `--question` |
