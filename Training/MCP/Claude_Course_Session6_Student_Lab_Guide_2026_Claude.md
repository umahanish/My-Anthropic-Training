# Model Context Protocol (MCP): Student Lab Guide
### Module 6: Standardizing How Claude Connects to Tools

**Tested on 13 December 2026** with Python 3.13, `fastmcp` 4.1.4 and 4.2.9, `mcp` 2.3.0, MCP Inspector 2.19.0 (Node.js 22) and Claude Code 2.1. Every lab runs offline, with no API key.

**What you will be able to do at the end:** build an MCP server, test it in memory, over stdio and **by URL**, connect it to Claude Code, explain what the MCP 2026-07-28 spec changed, and diagnose a server URL that "doesn't work" in under a minute.

**Legend:** 🟢 Core (Inspector or one command) · 🔵 Stretch (Python scripts) · 📓 also in the notebook `MCP_Labs_Notebook.ipynb`

**Your learning path** (new to MCP? follow it in order):

| Part | What | Time |
|---|---|---|
| **A. Concepts** | [`00_Start_Here_MCP_Concepts.md`](00_Start_Here_MCP_Concepts.md): MCP in plain language, with diagrams and a quiz | 30 min |
| **B. Build** | [`build_your_own/`](build_your_own/README.md): write your own server in 6 steps, with a checker that tells you what to fix | 75 min |
| **C. Test and connect** | **This guide**: the Inspector, resources and prompts, HTTP, testing by URL, Claude Code and connectors | 1.5 h of 🟢 labs, 2.5 h with every 🔵 lab |
| **D. Apply** | [`capstone/`](capstone/README.md): an MCP server for your own IT work | 60-90 min |

Keep [`MCP_Cheat_Sheet.md`](MCP_Cheat_Sheet.md) open while you work. Trainers: see [`TRAINER_GUIDE.md`](TRAINER_GUIDE.md).

**Running scenario:** Module 5 built a system that *finds* the right contract. This module wraps the same contract data as an MCP **server**: one standard interface that Claude Code, Claude Desktop, Claude.ai or any MCP client can plug into, instead of custom-wiring the lookup into every app.

---

## 0. Setup (10 min)

You need **Python 3.11+** and, for the Inspector labs, **Node.js 22.23+ or 24.22+** (`node --version`).

Work in the `Training/MCP` folder.

**Windows (PowerShell)**
```powershell
cd Training\MCP
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
cd Training/MCP
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
source .venv/bin/activate
```

Then check everything in one go:
```bash
python run_all_checks.py
```
Expected (the last line matters):
```
Python 3.13.x  fastmcp 4.2.9  mcp 2.3.0
[PASS] Lab 2.2 test_tool.py
...
13/13 passed
```

**Two things that changed in 2026 and break older MCP tutorials:**
- `pip install fastmcp` now gives **FastMCP 4**, which follows the **MCP 2026-07-28** spec. Server-initiated sampling (`ctx.sample()`) is gone from FastMCP 4, so code written for FastMCP 3 fails with `'Context' object has no attribute 'sample'`. Section 7 shows the replacement.
- The base `mcp` SDK 2.x renamed its own built-in FastMCP to `MCPServer` (`from mcp.server import MCPServer`). This course uses the standalone `fastmcp` package throughout; the `mcp-vs-code-mode` demo uses `MCPServer`.

**Files in this folder**

| File | Used in | What it is |
|---|---|---|
| `contract_server.py` | all labs | The MCP server: 4 tools, 1 resource template, 1 prompt. stdio by default, `--http` for a URL |
| `test_tool.py`, `test_resource.py`, `list_all.py` | Labs 2-4 | In-memory tests |
| `http_client.py` | Lab 5.2 | Calls the server by URL |
| `check_mcp_url.py` | Lab 6.1 | **Tests any MCP URL and explains failures** |
| `sampling_client.py` | Lab 7.2 | The MRTR guard pattern (replacement for sampling) |
| `MCP_Labs_Notebook.ipynb` | 📓 | The same labs, written to work inside Jupyter |
| `url_drills.py` | Lab 6.5 | Five mystery URLs to diagnose |
| `run_all_checks.py` | trainer | Pre-flight: runs every lab and reports PASS/FAIL |
| `build_your_own/` | Part B | Starter server, step checker and solution |
| `capstone/` | Part D | Capstone brief, rubric and an IT helpdesk example server |

---

## 1. MCP Architecture: Servers, Clients and Transports
**Format: reading, no lab, ~10 min.** New to MCP? Read [Part A](00_Start_Here_MCP_Concepts.md) first; this section is the short recap.

![MCP architecture: a host runs one client per connected server in a strict 1:1 relationship, and each server exposes tools, resources, and prompts over the same JSON-RPC protocol](images/mcp_architecture.png)

**The problem MCP solves:** without a standard, connecting *N* AI applications to *M* tools means *N × M* custom integrations. MCP makes it *N + M*: every tool builds one MCP server, every application builds one MCP client.

**Three roles:**
- **Host**: the AI application the user works in (Claude Desktop, Claude Code, Claude.ai, your own app).
- **Client**: lives inside the host and holds a 1:1 connection to one server.
- **Server**: a focused program that exposes **tools** (actions), **resources** (data) and **prompts** (reusable templates).

**Everything is JSON-RPC 2.0.** MCP defines the methods (`tools/list`, `tools/call`, `resources/read`, `prompts/get` ...); the envelope is always JSON-RPC.

**Transports, how the messages travel:**

| Transport | When | Notes |
|---|---|---|
| **stdio** | Local server, started by the host as a subprocess | No network. Default for `python contract_server.py` |
| **Streamable HTTP** | Remote or shared server, reached by **URL** (`http://127.0.0.1:8000/mcp`) | One endpoint, POST requests, responses as JSON or an SSE stream |
| HTTP+SSE | Old remote servers only | **Deprecated.** Use Streamable HTTP for anything new |

<details>
<summary><b>Already used MCP before 2026? What the 2026-07-28 spec changed</b> (skip on a first read)</summary>

This explains most "it worked last month" problems:
1. **Stateless.** No more `initialize` handshake or `Mcp-Session-Id`. Every request carries its protocol version and client capabilities in `_meta`. A new `server/discover` call lets a client ask what a server supports.
2. **Multi Round-Trip Requests (MRTR)** replace server-initiated requests. A server that needs input (an LLM completion, a user answer) returns `InputRequiredResult`; the client gets the input and **calls again**.
3. **Deprecated but still working during a 12-month window:** Sampling, Logging and Roots (SEP-2577), and the HTTP+SSE transport.
4. Results carry `resultType`, list results carry cache hints (`ttlMs`, `cacheScope`), and HTTP POSTs carry `Mcp-Method` / `Mcp-Name` headers so gateways can route without reading the body.

**Protocol eras:** clients and servers now agree on an *era*. **Legacy** is the 2025-11-25 handshake with sessions; **modern** is 2026-07-28, sessionless. FastMCP 4 serves both, and the FastMCP client picks modern automatically. The Inspector defaults to legacy. You will see both in this module.

Source: [MCP 2026-07-28 changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog.md), [FastMCP 3 → 4 upgrade guide](https://gofastmcp.com/docs/getting-started/upgrading/from-fastmcp-3).

</details>

---

## 2. Tools and the MCP Inspector

**Theory:** an MCP tool is a name, a description and a JSON Schema, like the Claude API tools in Module 4, except FastMCP generates the schema from your type hints and docstring. The **MCP Inspector** is the standard test tool for MCP: think Postman for MCP. It has a web UI and a command-line mode (`--cli`) for scripted checks.

### 🟢 Lab 2.1: Inspect the server over stdio *(15 min)*
1. Open `contract_server.py` and read it. Find the four `@mcp.tool()` functions, the `@mcp.resource()` and the `@mcp.prompt()`.
2. Command-line check first (fast, scriptable):
   ```bash
   npx @modelcontextprotocol/inspector --cli python contract_server.py --method tools/list
   ```
   Expected: JSON listing `list_vendors`, `check_contract_status`, `summarize_contract_risk` and `ask_client_llm_for_risk`, each with an `inputSchema`.
3. Web UI:
   ```bash
   npx @modelcontextprotocol/inspector python contract_server.py
   ```
   Inspector 2.x prints `MCP Inspector Web is up and running at: http://127.0.0.1:6274?MCP_INSPECTOR_API_TOKEN=...`. **Open that exact printed URL**; it carries the token. (Older guides mention port 6277: that proxy no longer exists in Inspector 2.x.)
4. Connect to the server, open **Tools**, pick `check_contract_status`, enter `Nimbus Cloud Services` and run it. Expected result:
   ```json
   {"end_date": "2026-09-25", "auto_renews": true, "notice_days": 30, "annual_value": 63000}
   ```
   If the server is not listed, choose **Add Server → Add manually**, Transport `stdio`, command `python`, argument `contract_server.py`.
5. Now enter `Acme`. You get `isError: true` and `No contract found for 'Acme'. Known vendors: ...`. The server raises `ToolError`, so the model gets a readable error instead of a fake "success".

### 🔵 Lab 2.2: Test the tool in code 📓 *(10 min)*
```bash
python test_tool.py
```
Expected:
```
Tools found: ['list_vendors', 'check_contract_status', 'summarize_contract_risk', 'ask_client_llm_for_risk']
Result: {'end_date': '2026-09-25', 'auto_renews': True, 'notice_days': 30, 'annual_value': 63000}
Expected error: No contract found for 'Acme'. Known vendors: Nimbus Cloud Services, BrightPath Security Solutions, Vertex Networking Group, Alderwood Office Supplies, Fixed-Term Consulting LLC.
```
The server also logs `Error calling tool 'check_contract_status'` for the Acme call. That is expected.

`Client(mcp)` connects straight to the server object: no subprocess, no network. This is what you use in a test suite (pytest), not the Inspector.

---

## 3. Resources and URIs

**Theory:**
- A **resource** exposes data (not an action), like a GET endpoint, identified by a URI. `contract://{vendor_name}` is a **resource template**: one pattern, many URIs.
- **URIs cannot contain raw spaces.** Some clients quietly pass them through, others refuse them. Design for the strict ones.

### 🔵 Lab 3.1: Strict vs lenient clients 📓 *(12 min)*
```bash
python test_resource.py
```
Expected:
```
Raw space    -> Provided resource URI is invalid: 'contract://Nimbus Cloud Services'
Encoded      -> {"end_date": "2026-09-25", "auto_renews": true, "notice_days": 30, "annual_value": 63000}
Slug         -> {"end_date": "2026-09-25", "auto_renews": true, "notice_days": 30, "annual_value": 63000}
```
1. The Python client **refuses** the raw space before anything is sent.
2. `urllib.parse.quote()` fixes it: `Nimbus%20Cloud%20Services`.
3. The better fix is design: the server accepts **slugs**, `contract://nimbus-cloud-services`.

### 🟢 Lab 3.2: Same reads in the Inspector *(5 min)*
In the Inspector, open **Resources**, find the `contract://{vendor_name}` template and read `contract://nimbus-cloud-services`. Then try `contract://Nimbus Cloud Services`: the Inspector is lenient and returns the data anyway.

**Discuss:** which client behaviour should your server depend on? (Neither. Use slugs.)

**✅ Checkpoint (Sections 2-3)**
1. The Inspector shows your tool but its description is empty. Why does that matter?
2. You need to expose a read-only list of service owners. Tool or resource?
3. Why does `contract://Nimbus Cloud Services` work in the Inspector but fail in the Python client?

<details><summary>Answers</summary>

1. The description is what the model reads to decide when to call the tool. Empty description, poor tool choice.
2. A resource, if the app attaches it as context; a tool, if the model should decide when to fetch it. Both are valid: say which and why.
3. Raw spaces are not valid in a URI. The Inspector is lenient, the Python client is strict. Design for strict clients: use slugs.
</details>

---

## 4. Prompts and the JSON-RPC Messages

![The tool call sequence: client sends tools/list, server returns its tool names, client sends tools/call with arguments, server returns the result, all JSON-RPC 2.0](images/mcp_sequence.png)

**Theory:** an MCP **prompt** is a reusable template the server offers and the user picks (often as a slash command in the host). Underneath, every action is a JSON-RPC message; reading them is how you debug.

### 🟢 Lab 4.1: Get a prompt, read the raw traffic *(10 min)*
1. In the Inspector, open **Prompts → renewal_review_prompt**, enter `Nimbus Cloud Services` and run it. Expected text: `Review the renewal terms for Nimbus Cloud Services and flag any urgent action needed.`
2. Open the **History** tab and find your `prompts/get` request. Its core is:
   ```json
   {
     "jsonrpc": "2.0",
     "id": 1,
     "method": "prompts/get",
     "params": {
       "name": "renewal_review_prompt",
       "arguments": {"vendor_name": "Nimbus Cloud Services"}
     }
   }
   ```
3. Set the server's **Protocol Era** to **Modern** (2026-07-28), reconnect and repeat. The request now also carries `params._meta` with `io.modelcontextprotocol/protocolVersion` and the client's capabilities, because there is no handshake any more. Compare the two.

Command-line version of step 1:
```bash
npx @modelcontextprotocol/inspector --cli python contract_server.py --method prompts/get --prompt-name renewal_review_prompt --prompt-args "vendor_name=Nimbus Cloud Services"
```

### 🔵 Lab 4.2: Discover everything programmatically 📓 *(10 min)*
```bash
python list_all.py
```
Expected:
```
Tools:      ['list_vendors', 'check_contract_status', 'summarize_contract_risk', 'ask_client_llm_for_risk']
Prompts:    ['renewal_review_prompt']
Resources:  []
Templates:  ['contract://{vendor_name}']
Prompt text: Review the renewal terms for Nimbus Cloud Services and flag any urgent action needed.
```
`Resources` is empty because the server only has a *template*, and templates are listed separately. FastMCP 4 uses snake_case fields (`uri_template`); the old `uriTemplate` still works but warns.

---

## 5. Streamable HTTP: Give the Server a URL

**Theory:** a stdio server lives and dies with the host that starts it. A server with a **URL** can be shared by many clients on many machines. Same server code, different transport.

### 🟢 Lab 5.1: Run the server over HTTP *(10 min)*
In a **separate terminal** (keep it open):
```bash
python contract_server.py --http
```
Expected, among the startup lines:
```
Starting MCP server 'Contract Server' with transport 'streamable-http' on http://127.0.0.1:8000/mcp
Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```
**Your server URL is `http://127.0.0.1:8000/mcp`.** Copy it from this line, never guess it, and note the `/mcp` path.

- Port 8000 busy? Run `python contract_server.py --http --port 8001` and use `:8001` everywhere below.
- **Jupyter users:** do not start the server inside a notebook cell. It fails with `RuntimeError: Already running asyncio in this thread`, and it would block the kernel anyway. Use a terminal, or `MCP_Labs_Notebook.ipynb`, which starts it as a separate process.

*Why not just open the URL in a browser?* A browser sends a plain GET, and the server answers `400` with `{"code": -32600, "message": "Bad Request: Missing session ID"}`. That is the server enforcing the protocol, not a fault. MCP clients POST JSON-RPC, so use one of the tools below.

### 🔵 Lab 5.2: Call the server by URL 📓 *(10 min)*
With the server still running:
```bash
python http_client.py
```
Expected (the risk sentence depends on today's date):
```
Connected to http://127.0.0.1:8000/mcp
Tools: ['list_vendors', 'check_contract_status', 'summarize_contract_risk', 'ask_client_llm_for_risk']
Result: {'end_date': '2026-09-25', 'auto_renews': True, 'notice_days': 30, 'annual_value': 63000}
  [server log] Looking up Nimbus Cloud Services...
  [server log] Notice deadline is 2026-08-26
Risk:   Nimbus Cloud Services: the notice deadline (2026-08-26) has passed, so the contract renews automatically at $63,000 a year unless the vendor agrees otherwise.
```
The only change from Lab 2.2 is `Client("http://127.0.0.1:8000/mcp")` instead of `Client(mcp)`.

The `[server log]` lines arrive **while the tool is still running**: that is MCP logging (`ctx.info()`), covered in Section 7.

**✅ Checkpoint (Sections 4-5)**
1. What is the only line that changes between an in-memory client and an HTTP client?
2. You open `http://127.0.0.1:8000/mcp` in a browser and get `Missing session ID`. Is the server broken?
3. Why should you not start the server inside a Jupyter cell?

<details><summary>Answers</summary>

1. `Client(mcp)` becomes `Client("http://127.0.0.1:8000/mcp")`. Same calls, same results.
2. No. A browser sends a GET; MCP clients POST JSON-RPC. The server is enforcing the protocol.
3. `mcp.run()` blocks and needs its own event loop; Jupyter already runs one (`Already running asyncio in this thread`).
</details>

---

## 6. Testing an MCP Server by URL

Most "MCP doesn't work" reports start here. Climb the four rungs in order: **checker → Inspector → Claude Code → Claude.ai**. Each rung adds one more thing that can go wrong, so don't skip one.

### 🟢 Lab 6.1: The URL checker 📓 *(15 min)*
```bash
python check_mcp_url.py http://127.0.0.1:8000/mcp --tool check_contract_status --arg "vendor_name=Nimbus Cloud Services"
```
Expected:
```
[PASS] URL shape: http://127.0.0.1:8000/mcp
[PASS] TCP: something is listening on 127.0.0.1:8000
[PASS] HTTP: POST answered 200 by 'Contract Server' (handshake era, protocol 2025-11-25)
[PASS] MCP: 4 tool(s): list_vendors, check_contract_status, summarize_contract_risk, ask_client_llm_for_risk
[    ]   list_vendors()
[    ]   check_contract_status(vendor_name: string)
[    ]   summarize_contract_risk(vendor_name: string)
[    ]   ask_client_llm_for_risk(vendor_name: string)
[    ] prompts: renewal_review_prompt
[    ] resources: contract://{vendor_name}
[PASS] Called check_contract_status: {'end_date': '2026-09-25', 'auto_renews': True, 'notice_days': 30, 'annual_value': 63000}

All checks passed: this URL works from this machine.
```
The checker climbs four steps (URL shape, TCP port, raw HTTP status, full MCP session) and stops at the first failure **with the fix**. It works on any MCP server, not only this one; add `--header "Authorization: Bearer ..."` for servers that need a token.

**Break it on purpose** and read each message:

| Try this | You should see |
|---|---|
| Stop the server (Ctrl+C), run the checker | `FAIL Nothing answered on 127.0.0.1:8000` and the start-the-server fix |
| `python check_mcp_url.py http://127.0.0.1:8000/` | `FAIL HTTP 404` and "FastMCP serves MCP at /mcp" |
| `python check_mcp_url.py http://127.0.0.1:8000/mcp/` | `WARN HTTP 307: the server redirects to .../mcp`, then PASS |
| `python check_mcp_url.py http://127.0.0.1:8001/mcp` (wrong port) | `FAIL Nothing answered on 127.0.0.1:8001` |
| `--tool check_contract_status --arg "vendor_name=Acme"` | `FAIL The URL works and check_contract_status answered, but it returned an error: No contract found...` The URL is fine; the tool refused the value |
| `--tool check_status` (a tool that doesn't exist) | `FAIL The URL works, but this server has no tool called 'check_status'` and the real names |

The indented lines under `MCP: 4 tool(s)` are each tool's **contract**: its name, its parameters and their types. Call a tool with exactly those names. The server holds all five course contracts (Nimbus, BrightPath, Vertex, Alderwood, Fixed-Term), the same ones as the Module 5 RAG lab.

> **New: the one-command lab.** [`quick_lab/README.md`](quick_lab/README.md) runs a server with one command and opens a test page in the browser, so students can test every tool and scenario at a URL before they use the checker or the Inspector. It has two scenarios: contracts (with last week's RAG search as a tool) and a travel assistant.

### 🟢 Lab 6.2: The Inspector by URL *(10 min)*
Command line:
```bash
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --method tools/list
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --method tools/call --tool-name check_contract_status --tool-arg "vendor_name=Nimbus Cloud Services"
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --method resources/read --uri contract://nimbus-cloud-services
```
Expected for the `tools/call` (shortened):
```json
{
  "content": [{"type": "text", "text": "{\"end_date\":\"2026-09-25\",\"auto_renews\":true,\"notice_days\":30,\"annual_value\":63000}"}],
  "structuredContent": {"end_date": "2026-09-25", "auto_renews": true, "notice_days": 30, "annual_value": 63000},
  "isError": false
}
```
Web UI, with the server already filled in:
```bash
npx @modelcontextprotocol/inspector --transport http --server-url http://127.0.0.1:8000/mcp
```
Open the printed URL with its token, connect to the server named `127.0.0.1:8000`, and repeat Labs 2.1 to 4.1 over HTTP. To add it by hand instead: **Add Server → Add manually**, Transport **Streamable HTTP**, URL `http://127.0.0.1:8000/mcp`.

### 🟢 Lab 6.3: Claude Code by URL *(10 min)*
Claude Code runs on your machine, so it can reach `127.0.0.1`:
```bash
claude mcp add --transport http contracts http://127.0.0.1:8000/mcp
claude mcp list
```
Expected: `contracts: http://127.0.0.1:8000/mcp (HTTP) - ✔ Connected`.
Start `claude` in this folder, type `/mcp` to see the server and its tools, then ask *"When is the notice deadline for the Nimbus Cloud Services contract?"* and approve the tool call.

The stdio version needs no server terminal: `claude mcp add --transport stdio contracts-local -- python contract_server.py`. Clean up afterwards with `claude mcp remove contracts` (and `contracts-local`).

### 🔵 Lab 6.4: Claude.ai / Claude Desktop custom connector (trainer demo) *(15 min)*
**Why `http://127.0.0.1:8000/mcp` cannot work here:** Claude.ai and Claude Desktop custom connectors call your server **from Anthropic's cloud**, not from your laptop, so they need a **public HTTPS URL**. To test a local server, expose it with a tunnel ([connector testing docs](https://claude.com/docs/connectors/building/testing)).

1. Start a tunnel to port 8000, for example a Cloudflare quick tunnel (`cloudflared` must be installed):
   ```bash
   cloudflared tunnel --url http://127.0.0.1:8000
   ```
   It prints a URL such as `https://abc123.trycloudflare.com`.
2. Check it: `python check_mcp_url.py https://abc123.trycloudflare.com/mcp`.
   **Expected with recent FastMCP (4.2.2 and later): `FAIL HTTP 421 ... Misdirected Request`.** A FastMCP server bound to 127.0.0.1 only answers requests whose `Host` is `127.0.0.1`, `localhost` or `::1`. This protects you from DNS-rebinding attacks, and it also blocks your tunnel, a LAN IP and any reverse proxy.
3. Restart the server allowing the tunnel's hostname, then run the checker again until every line passes:
   ```bash
   python contract_server.py --http --allow-host abc123.trycloudflare.com
   ```
   In your own servers: `mcp.run(transport="streamable-http", allowed_hosts=["abc123.trycloudflare.com"])`, or set `FASTMCP_HTTP_ALLOWED_HOSTS='["abc123.trycloudflare.com"]'`.
4. In Claude: **Customize → Connectors → add a custom connector** with URL `https://abc123.trycloudflare.com/mcp`. Check that it shows **Connected** and lists the 4 tools under Tool permissions, then turn it on in a chat and ask the Nimbus question. On Team and Enterprise plans an owner may have to allow custom connectors first.
5. **Shut the tunnel down when you finish.** This demo server has no authentication: anyone with the URL can call it. That is fine for demo data and never for real data (see Lab 8.1).

### 🟢 Lab 6.5: URL drills (team race) *(15 min)*
Five URLs, one server. Some work, some don't. Find out which, and the fix for each, using only the checker.
```bash
python url_drills.py
```
It starts a server and prints URLs **A** to **E**. In a second terminal, run `python check_mcp_url.py <URL>` on each one and write down: works / doesn't work, and the fix. Press Enter in the first terminal when you're done.

<details><summary>Answers</summary>

- **A** `.../` : 404, no path. FastMCP serves MCP at `/mcp`.
- **B** `.../sse` : 404, `/sse` is the old, deprecated HTTP+SSE endpoint. Use `/mcp`.
- **C** another port: nothing is listening there. Copy the port from the server's startup line.
- **D** `.../mcp/` : works with a WARN. The trailing slash gets a 307 redirect that some clients won't follow. Drop the slash.
- **E** `.../mcp` : works. This is the real URL.
</details>

**✅ Checkpoint (Section 6)**
1. Claude Code connects to `http://127.0.0.1:8000/mcp` but a Claude.ai custom connector can't. Why?
2. Through a tunnel, the checker reports `HTTP 421`. What do you change?
3. In what order do you test a new server URL, and why that order?

<details><summary>Answers</summary>

1. Claude Code runs on your machine; Claude.ai connectors call from Anthropic's cloud, which can't reach your `127.0.0.1`. Use a public HTTPS tunnel.
2. Restart the server with `--allow-host <tunnel hostname>`. FastMCP refuses unknown Host headers on a loopback bind.
3. Checker → Inspector → Claude Code → Claude.ai. Each step adds one more thing that can fail, so the first failure tells you where the problem is.
</details>

**Next:** apply it to your own work in the [capstone](capstone/README.md). Sections 7 and 8 are advanced material for fast finishers or a second day.

### Troubleshooting: "my MCP URL doesn't work"

| Symptom | Cause | Fix |
|---|---|---|
| `Connection refused`, or checker "Nothing answered" | Server not running, or on another port | Start `python contract_server.py --http`; copy the URL from its startup line |
| `404 Not Found` | Wrong path | Use `/mcp`, not `/` or `/sse` |
| `307 Temporary Redirect` | Trailing slash `/mcp/` | Use `/mcp` |
| Browser shows `-32600 Missing session ID` | A browser GET is not an MCP request | Use the checker, the Inspector or a client |
| `406 Not Acceptable` | Client didn't send `Accept: application/json, text/event-stream` | Use a real MCP client |
| `421 Misdirected Request` | FastMCP Host guard: tunnel, LAN IP or proxy hostname | `--allow-host <hostname>` (Lab 6.4) |
| `401 Unauthorized` | Server needs a token or OAuth | `--header "Authorization: Bearer ..."`, or the Inspector's auth settings |
| `403 Forbidden` | Origin check, firewall or WAF | Read the server log; for Claude connectors, allow Anthropic's traffic |
| `405` on `OPTIONS` from a browser-based tool | The server sends no CORS headers | Use a tool that connects from a backend (Inspector, the checker) |
| `RuntimeError: Already running asyncio in this thread` | `mcp.run()` inside Jupyter | Run the server in a terminal or as a subprocess (📓 notebook) |
| `asyncio.run() cannot be called from a running event loop` | `asyncio.run()` inside Jupyter | Use `await main()` in the notebook |
| `'Context' object has no attribute 'sample'` | FastMCP 3 code on FastMCP 4 | Use the MRTR guard pattern (Lab 7.2) or call an LLM directly |
| Works with `127.0.0.1`, fails with `localhost` | IPv6 `::1` vs IPv4 on some Windows setups | Use `127.0.0.1` in URLs |
| Claude.ai connector can't reach `localhost` | Claude connects from the cloud | Tunnel and `--allow-host` (Lab 6.4), or use Claude Code |
| `npx` fails, or the Inspector won't start | Node too old, or a corporate proxy | Node 22.23+; configure npm's proxy as your IT policy says |
| URL passes, but a contract lookup says `No contract found` | The value isn't in the server's data, or the name is spelled differently | Use a name from the error's "Known vendors" list. Older copies of `contract_server.py` held only Nimbus and Brightpath: update to the current file, which has all five |
| An older checker said `MCP session failed: ToolError` | The URL worked; the tool refused the arguments | Update `check_mcp_url.py`: it now reports this as a tool error and shows each tool's parameters |
| Port 8000 already in use | Another program has it | `--port 8001`; find it with `netstat -ano \| findstr :8000` (Windows) or `lsof -i :8000` |

---

## 7. Advanced: Logging, Notifications and Borrowing the Client's Model (Project)

**Theory:**
- **Logging**: the server sends progress messages mid-call (`ctx.info()`, `ctx.warning()`). You saw them as `[server log]` lines. The 2026-07-28 spec **deprecates** Logging (SEP-2577), but it keeps working during the deprecation window, and FastMCP prints `MCPDeprecationWarning: The logging capability is deprecated`. In production, log to stderr or OpenTelemetry.
- **Notifications**: fire-and-forget messages such as "my tool list changed". In 2026-07-28 a client opts in with `subscriptions/listen`; progress and log messages ride on the response stream of the request they belong to.
- **Sampling** (a server asking the *client's* LLM to write text) is **deprecated** in the spec and **removed from FastMCP 4** (`ctx.sample()` no longer exists). The two replacements:
  1. **Call an LLM directly** from the tool with your own API key (Module 4). The default choice.
  2. **MRTR guard pattern**: the tool returns `InputRequiredResult` asking for a completion; the client runs it and calls the tool again with the answer. Use it when the point is to borrow the user's model and billing.

### 🔵 Lab 7.1: Watch logging live *(10 min)*
Call `summarize_contract_risk` in the Inspector (stdio or HTTP) with `Nimbus Cloud Services`. The log messages show up in the Inspector's server log or notifications panel **before** the result. Then read the tool in `contract_server.py`: it is plain date arithmetic, with no LLM, no key and no network.

### 🔵 Project 7.2: Borrow the client's model with MRTR 📓 *(25 min)*
1. Read `ask_client_llm_for_risk` in `contract_server.py`. Find the two rounds: `ctx.input_responses is None` (round 1, return `InputRequiredResult`) and the continuation (round 2, read the answer under the key `"risk"`).
2. Run the client, which answers offline with a stand-in "model":
   ```bash
   python sampling_client.py
   ```
   Expected:
   ```
   [server log] Round 1: asking the client's model for a completion
   [client] server asked my model: Contract for Nimbus Cloud Services: ends 2026-09-25, auto-renews: True, notice required: 30 days. In one sentence, state the renewal risk.
   [server log] Round 2: received the client's completion
   Final answer: Offline stand-in: notice window is short and the contract auto-renews, so act now.
   ```
   You also see the logging deprecation warning from the theory above.
3. Optional, with a key: `pip install anthropic`, set `ANTHROPIC_API_KEY`, then `python sampling_client.py --claude`. Same server, real answer.
4. **Extend it:** add a tool `draft_cancellation_notice(vendor_name)` that uses the same pattern to have the client's model draft a two-sentence notice. Test it with a changed `sampling_handler`.

**Debrief:** this module's own code broke between FastMCP 3 and 4 because the protocol changed underneath it. For a production MCP server you ship: pin `fastmcp` to a major version (`requirements.txt` uses `>=4.1,<5`), keep a pre-flight like `run_all_checks.py` in CI, and prefer direct LLM calls over borrowing the client's model unless borrowing is the point. What would you add to the pre-flight for your own server?

---

## 8. 2026 Hands-On Extension

Code for this lab lives in [`Training/Python-Labs-2026`](../Python-Labs-2026/README.md). It also runs offline with `--mock`.

### 🔵 Lab 8.1: Secure your MCP server *(25 min)*
Production MCP servers need security controls the earlier labs skipped. Use [`lab06_mcp_security.py`](../Python-Labs-2026/lab06_mcp_security.py).
1. `python lab06_mcp_security.py --test` and read the four results: least privilege, validation, injection flag, audit log.
2. Open it in the Inspector: `npx @modelcontextprotocol/inspector python lab06_mcp_security.py`. Call `get_vendor_notes` with `VNG-2025-0219` and read the planted instruction inside the vendor note.
3. Try `NCS-2025-0142; DROP TABLE` as a reference. Where is it rejected: in your code, or before it?
4. **Debrief:** the rejected calls are missing from the audit log. Where should production logging live so it sees them too? And Lab 6.4 put an unauthenticated server on a public URL: what would you require before doing that with real contract data?

---

## Trainer notes
- Full timings, a live demo script, common sticking points and the assessment rubric are in [`TRAINER_GUIDE.md`](TRAINER_GUIDE.md).
- Run `python run_all_checks.py --inspector` on the classroom image the day before. It runs every lab, starts the HTTP server on a free port, tests it by URL, checks the Host guard, and runs the Inspector CLI over stdio and HTTP.
- `summarize_contract_risk` output depends on today's date. In December 2026 both demo contracts are past their notice deadlines, so students see "has passed".
- Older versions of this guide (`Claude_Course_Session6_Student_Lab_Guide.md`, `..._v1.md`) target FastMCP 3 and the 2025 spec. Use this one.
