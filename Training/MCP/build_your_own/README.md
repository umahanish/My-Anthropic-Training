# Build Your Own MCP Server
### Module 6, Part B: write a server yourself, one checked step at a time (about 75 minutes)

You start from `my_server.py`, a file with six empty steps (the demo data and a lookup helper are in `contract_data.py`; you don't edit that file). After each step you run **one command** that tests your server the way a real MCP client does and tells you exactly what to fix. At the end, Claude uses the server you wrote.

**Before you start:** do the Setup in the [lab guide](../Claude_Course_Session6_Student_Lab_Guide_2026_Claude.md#0-setup-10-min) (a virtual environment with `pip install -r requirements.txt`), then:

```bash
cd build_your_own
python check_step.py 1
```

Expected, since you haven't written anything yet:
```
[FAIL] Step 1 (Your first tool): No tool named 'list_vendors'. Tools found: none.
       Fix: Uncomment the STEP 1 block and put @mcp.tool() on the line above 'def list_vendors'.
```
A FAIL with a clear fix is the checker working. Every step goes **FAIL → edit → PASS**.

**Jupyter users:** edit `my_server.py` in the Jupyter editor and run the checker from a cell: `!python check_step.py 1`.

**Stuck for more than 5 minutes?** Compare with `my_server_solution.py`.

**How to fill in a step:** in `my_server.py`, under the step's heading, delete the `# ` at the start of each code line and replace every `____` with real code. Keep the indentation (4 spaces inside a function).

| Step | You add | Time | You learn |
|---|---|---|---|
| 1 | `list_vendors` tool | 10 min | A tool is a function + decorator; the docstring is the model's instruction |
| 2 | `check_contract_status(vendor_name)` | 10 min | Typed inputs become a JSON schema; errors the model can read |
| 3 | `contract://{vendor_name}` resource | 10 min | Data with an address, vs actions |
| 4 | `renewal_review_prompt` | 5 min | Reusable templates the user picks |
| 5 | `notice_deadline` tool, written by you | 15 min | Real logic in a tool; tests that catch hard-coding |
| 6 | Run it by URL | 10 min | Same server over Streamable HTTP, tested with the URL checker |
| 7 | Connect it to Claude | 15 min | Claude Code and the Inspector using *your* server |

---

## Step 1: your first tool

Fill in the STEP 1 block:
```python
@mcp.tool()
def list_vendors() -> list[str]:
    """List every vendor that has a contract on file."""
    return [name.title() for name in CONTRACTS]
```
```bash
python check_step.py 1
```
Expected:
```
[PASS] Step 1 (Your first tool): list_vendors -> ['Nimbus Cloud Services', 'Brightpath Security Solutions']

All checked steps pass. On to step 2!
```
**What just happened:** `@mcp.tool()` registered the function. FastMCP turned the name into the tool name, the docstring into the description, and the `-> list[str]` into an output schema. The checker connected an MCP client to your server **in memory** and called the tool.

Try it: delete the docstring and run the check again. The checker refuses a tool with no description, because the model would have nothing to go on.

## Step 2: a tool with an input, and a clear error

Fill in STEP 2 (`vendor_name: str` and `find_contract(vendor_name)`), then `python check_step.py 2`. Expected:
```
[PASS] Step 2 (A tool with an input and an error): check_contract_status -> {'end_date': '2026-09-25', ...}; Acme -> isError (good)
```
**What just happened:** the type hint `str` became `{"vendor_name": {"type": "string"}}` in the tool's input schema, which is how the model knows what to pass. For `Acme`, `find_contract()` raised `ToolError`, so the client got `isError: true` and a message listing the known vendors. The model can read that and recover; a fake "success" with empty data would mislead it.

## Step 3: a resource

Fill in STEP 3 with `{vendor_name}` in the URI, then `python check_step.py 3`. Expected:
```
[PASS] Step 3 (A resource): contract://nimbus-cloud-services -> {"end_date": "2026-09-25", ...}
```
**What just happened:** the `{vendor_name}` placeholder made this a *resource template*: one pattern, one URI per vendor. The name in braces must match the function argument. We use slugs (`nimbus-cloud-services`) because URIs can't contain spaces.

## Step 4: a prompt

Fill in STEP 4, then `python check_step.py 4`. Expected:
```
[PASS] Step 4 (A prompt): renewal_review_prompt -> Review the renewal terms for Nimbus Cloud Services and flag any urgent action needed.
```
In Claude Code this prompt appears as a slash command (step 7).

## Step 5: your own tool (no skeleton)

Write `notice_deadline(vendor_name: str) -> str` yourself. It returns the last day to give notice: **end date minus notice days**, as `"YYYY-MM-DD"`. The hints are in the file. Then `python check_step.py 5`. Expected:
```
[PASS] Step 5 (Your own tool with logic): notice_deadline -> 2026-08-26 (and it computes, not hard-codes)
```
The checker also adds a hidden contract while it tests, so a hard-coded `return "2026-08-26"` fails:
```
[FAIL] Step 5 (Your own tool with logic): For a contract ending 2027-01-31 with 10 days' notice you returned '2026-08-26'; expected '2027-01-21'.
```

## Step 6: give your server a URL

The STEP 6 code is already at the bottom of the file: read it. `python my_server.py --http` serves Streamable HTTP. The checker does it for you on a free port and runs the URL checker against it:
```bash
python check_step.py 6
```
Expected (ports differ):
```
[PASS] Step 1 ... Step 5 ...
Step 6: starting your server over HTTP and running the URL checker...
        [PASS] URL shape: http://127.0.0.1:54321/mcp
        [PASS] TCP: something is listening on 127.0.0.1:54321
        [PASS] HTTP: POST answered 200 by 'My Contract Server' (handshake era, protocol 2025-11-25)
        [PASS] MCP: 3 tool(s): list_vendors, check_contract_status, notice_deadline
        ...
[PASS] Step 6 (Test your server by URL): Your server works by URL (http://127.0.0.1:54321/mcp). Next: connect it to Claude (README, step 7).
```
Run `python check_step.py all` any time to recheck everything.

## Step 7: connect your server to Claude

Start your server in its own terminal and leave it running:
```bash
python my_server.py --http
```
Its URL is `http://127.0.0.1:8000/mcp` (if 8000 is taken: `python my_server.py --http --port 8001`).

**With Claude Code** (in a second terminal):
```bash
claude mcp add --transport http my-contracts http://127.0.0.1:8000/mcp
claude mcp list
```
Expected: `my-contracts: http://127.0.0.1:8000/mcp (HTTP) - ✔ Connected`. Start `claude`, type `/mcp` to see your three tools, then ask:

> *What is the notice deadline for the Brightpath contract, and how much is it worth a year?*

Approve the tool calls. Claude calls **your** `notice_deadline` and `check_contract_status`. Type `/` and find your prompt among the commands, as `/mcp__my-contracts__renewal_review_prompt`. Remove it afterwards with `claude mcp remove my-contracts`.

**Without Claude Code:** use the MCP Inspector web UI against the same URL:
```bash
npx @modelcontextprotocol/inspector --transport http --server-url http://127.0.0.1:8000/mcp
```
Open the printed link (it includes a token), connect, and run each tool from the **Tools** tab.

**Claude.ai or Claude Desktop connectors** can't reach `127.0.0.1`, because they connect from Anthropic's cloud. That needs a public HTTPS tunnel: Lab 6.4 in the lab guide.

---

## ✅ Checkpoint

1. You renamed `list_vendors` to `vendors`. What changes for Claude?
2. Why does the checker insist on `isError` for `Acme` instead of an empty `{}`?
3. Your tool works in step 5 but Claude never calls it. What do you look at first?

<details>
<summary>Answers</summary>

1. The tool's name, so Claude sees a tool called `vendors`. Names and docstrings are the model's whole picture of a tool, so pick them with care.
2. An error tells the model the call failed and why (with the known vendors), so it can retry with a correct name or tell you. An empty success looks like "this vendor has no terms", which is wrong.
3. The **docstring**: does it say what the tool does and when to use it? Then the input names and types.
</details>

## Stretch goals (pick one)
- Add a `contracts_due_within(days: int) -> list[str]` tool and test it in Claude Code with *"Which contracts need notice in the next 60 days?"*
- Mark your read-only tools: `@mcp.tool(annotations={"readOnlyHint": True})`. See how the capstone example does it.
- Write a pytest file for your server using `Client(mcp)` like `check_step.py` does.

**Next:** the lab guide's Sections 2 to 6 use the full course server (`contract_server.py`) for the Inspector, URL testing and Claude connectors. Then the [capstone](../capstone/README.md).
