# Capstone: an MCP server for your own IT work
### Module 6, Part D (60 to 90 minutes, alone or in pairs)

**Brief:** pick one system from your own job and build a small MCP server for it, with demo data. Then connect it to Claude Code (or the Inspector) and show Claude answering a real question with it.

Good choices for IT professionals:
- **Helpdesk / ITSM:** search the knowledge base, look up a ticket, open a ticket (the worked example below)
- **Asset inventory / CMDB:** find a device by user, list laptops due for refresh, show warranty end dates
- **On-call and monitoring:** who is on call, recent alerts for a service, a runbook by alert name
- **Access requests:** which groups a user is in, what a group grants, raise a request
- **Change management:** upcoming changes this week, change freeze dates, conflicts for a window

Keep the data in a Python dict, a CSV or a JSON file. **No real systems, real credentials or real personal data** in a training server.

## Worked example: `it_helpdesk_server.py`

```bash
python test_helpdesk.py
```
Expected (the new ticket id can differ):
```
Tool search_kb      read-only=True
Tool get_ticket     read-only=True
Tool create_ticket  read-only=False
search_kb   -> [{'id': 'KB-001', 'title': 'Reset your VPN client', ...}, ...]
get_ticket  -> {'id': 'INC-1001', 'title': 'VPN drops every 10 minutes', 'priority': 'high', ...}
create      -> INC-1003 open
bad priority-> isError: True
kb://KB-003 -> # Printer shows offline
prompt      -> Get ticket INC-1001, search the knowledge base for its probl...
```
Then connect it the same way as your contract server:
```bash
python it_helpdesk_server.py --http --port 8002
claude mcp add --transport http helpdesk http://127.0.0.1:8002/mcp
```
and ask Claude: *"INC-1001 keeps coming back. Is there a KB article for it? If not, open a high-priority ticket for a.khan."*

Read the server for the patterns the rubric rewards: `Literal["low", "medium", "high", "critical"]` (the model sees the allowed values, and `urgent` is refused), read-only annotations, and errors that tell the model what to do next.

## Steps
1. **Design on paper (10 min).** Write 2 to 4 tools as `name(inputs) -> output` with a one-line docstring each. Mark each read-only or write. Add one resource or prompt if it fits naturally.
2. **Build (30 min).** Copy `it_helpdesk_server.py` or your `build_your_own/my_server.py` as a starting point.
3. **Test in memory (10 min).** Write a small test like `test_helpdesk.py`, including one call that must fail.
4. **Test by URL (5 min).** `python ../check_mcp_url.py http://127.0.0.1:PORT/mcp` until every line passes.
5. **Demo (5 min per person).** Show Claude Code or the Inspector using it, and one design choice you'd defend.

## Rubric (20 points)

| Area | 0 | 2 | 4 |
|---|---|---|---|
| **Tool design** | One giant do-everything tool | Separate tools, unclear names | Small, single-purpose tools with names a colleague understands |
| **Descriptions and types** | No docstrings | Docstrings but vague, or `str` for everything | Clear docstrings saying when to use each tool; typed inputs, `Literal` for fixed choices |
| **Errors** | Crashes or fake success | Errors without guidance | `ToolError` messages that tell the model how to recover |
| **Safety** | Writes without care | Writes are marked | Read-only by default, writes marked and validated, no secrets in results |
| **Works end to end** | Doesn't start | Works in memory only | Passes the URL checker and answers a real question in Claude Code or the Inspector |

**Discussion for the demo:** what would you need to add before this server touched the real system? (Authentication, least-privilege service account, input validation, audit logging, rate limits: see Lab 8.1.)
