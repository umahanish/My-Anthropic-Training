"""Build Your Own MCP Server: SOLUTION (all six steps done).

Trainers: this is the finished version of ../my_server.py.

You build this server one step at a time. After each step, run the checker:

    python check_step.py 1        # then 2, 3, ... 6
    python check_step.py all      # every step

The checker tells you exactly what is missing. Stuck? Compare with solution/my_server.py,
but try for 5 minutes first: typing it yourself is how it sticks.

How to use this file: under each STEP, remove the "# " in front of the code lines and
fill in every ____ blank. Keep the indentation exactly as shown.
"""

from datetime import date, timedelta

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

# The server object. Its name is what clients show in their server list.
mcp = FastMCP("My Contract Server")

# Demo data: two vendor contracts. Keys are lower-case vendor names.
CONTRACTS = {
    "nimbus cloud services": {
        "end_date": "2026-09-25",
        "auto_renews": True,
        "notice_days": 30,
        "annual_value": 63000,
    },
    "brightpath security solutions": {
        "end_date": "2026-10-10",
        "auto_renews": True,
        "notice_days": 45,
        "annual_value": 24000,
    },
}


def find_contract(vendor_name: str) -> dict:
    """Find a contract by name or slug ('Nimbus Cloud Services' or 'nimbus-cloud-services')."""
    key = vendor_name.replace("-", " ").strip().lower()
    if key not in CONTRACTS:
        known = ", ".join(name.title() for name in CONTRACTS)
        # ToolError reaches the client as isError: true. The model reads this message.
        raise ToolError(f"No contract found for {vendor_name!r}. Known vendors: {known}.")
    return CONTRACTS[key]


# ---------------------------------------------------------------------------------------
# STEP 1: your first tool
# A tool is a Python function with @mcp.tool() on top. FastMCP turns the function name,
# the type hints and the docstring into the tool's name, input schema and description.
# The docstring matters: it is what the model reads to decide when to call the tool.
#
@mcp.tool()
def list_vendors() -> list[str]:
    """List every vendor that has a contract on file."""
    return [name.title() for name in CONTRACTS]


# ---------------------------------------------------------------------------------------
# STEP 2: a tool with an input, and a clear error
# The model passes vendor_name. find_contract() raises ToolError for an unknown vendor,
# so the model gets a readable error instead of a fake success.
#
@mcp.tool()
def check_contract_status(vendor_name: str) -> dict:
    """Look up the renewal terms of a vendor contract by vendor name."""
    return find_contract(vendor_name)


# ---------------------------------------------------------------------------------------
# STEP 3: a resource (read-only data with an address)
# A resource is like a GET endpoint: data, not an action. {vendor_name} in the URI becomes
# the function argument. Clients read it as contract://nimbus-cloud-services
#
@mcp.resource("contract://{vendor_name}")
def contract_resource(vendor_name: str) -> dict:
    """A contract's raw terms, addressed by slug, e.g. contract://nimbus-cloud-services"""
    return find_contract(vendor_name)


# ---------------------------------------------------------------------------------------
# STEP 4: a prompt (a reusable template the user picks)
# Hosts such as Claude Code show prompts as slash commands.
#
@mcp.prompt()
def renewal_review_prompt(vendor_name: str) -> str:
    """Ask for a review of a contract's renewal risk."""
    return f"Review the renewal terms for {vendor_name} and flag any urgent action needed."


# ---------------------------------------------------------------------------------------
# STEP 5: your own tool, with real logic
# Write a tool named notice_deadline(vendor_name: str) -> str that returns the last day
# to give notice, as an ISO date string like "2026-08-26".
#   notice deadline = end_date minus notice_days
# Hints: date.fromisoformat("2026-09-25") gives a date; timedelta(days=30) is 30 days;
#        a date's .isoformat() gives "YYYY-MM-DD". Don't forget the docstring.
#
@mcp.tool()
def notice_deadline(vendor_name: str) -> str:
    """Return the last day to give notice on a vendor contract, as YYYY-MM-DD."""
    c = find_contract(vendor_name)
    deadline = date.fromisoformat(c["end_date"]) - timedelta(days=c["notice_days"])
    return deadline.isoformat()


# ---------------------------------------------------------------------------------------
# STEP 6: give the server a URL (already written for you, read it)
# python my_server.py                 -> stdio: the client starts this file as a subprocess
# python my_server.py --http          -> Streamable HTTP at http://127.0.0.1:8000/mcp
# python my_server.py --http --port 8001
if __name__ == "__main__":
    import sys

    if "--http" in sys.argv:
        port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8000
        mcp.run(transport="streamable-http", host="127.0.0.1", port=port)
    else:
        mcp.run()
