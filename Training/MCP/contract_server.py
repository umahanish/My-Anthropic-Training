"""Contract Server: the MCP server used in every lab of Module 6.

One file, three ways to run it:

    python contract_server.py                      # stdio (Inspector, Claude Desktop, Claude Code)
    python contract_server.py --http               # Streamable HTTP on http://127.0.0.1:8000/mcp
    python contract_server.py --http --port 8001   # another port if 8000 is taken

Reaching it through a tunnel or from another machine (Lab 6.4):

    python contract_server.py --http --allow-host abc123.trycloudflare.com

Written for FastMCP 4.x (pip install -r requirements.txt) and the MCP 2026-07-28 spec.
Everything here works offline: no API key is needed for any lab.
"""

from __future__ import annotations

import argparse
import os
from datetime import date, timedelta
from urllib.parse import unquote

try:
    from fastmcp import Context, FastMCP
    from fastmcp.exceptions import ToolError
    from mcp.types import (
        CreateMessageRequest,
        CreateMessageRequestParams,
        CreateMessageResult,
        InputRequiredResult,
        SamplingMessage,
        TextContent,
    )
except ModuleNotFoundError as exc:  # friendlier than a bare traceback in class
    raise SystemExit(
        "FastMCP 4 is not installed for this Python.\n"
        "  Windows:     .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n"
        "  macOS/Linux: .venv/bin/python -m pip install -r requirements.txt"
    ) from exc

mcp = FastMCP(
    "Contract Server",
    instructions="Read-only lookups of vendor contract renewal terms. Demo data only.",
)

# Demo data, shared with Modules 2-5. Keys are lower-case vendor names.
CONTRACTS: dict[str, dict] = {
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
    # The other three course contracts (same data as the Module 5 RAG lab), so every vendor
    # students met in Modules 2-5 can be looked up through the MCP URL too.
    "vertex networking group": {
        "end_date": "2026-11-05",
        "auto_renews": True,
        "notice_days": 60,
        "annual_value": 19500,
    },
    "alderwood office supplies": {
        "end_date": "2026-12-15",
        "auto_renews": True,
        "notice_days": 60,
        "annual_value": 4200,
    },
    "fixed-term consulting llc": {
        "end_date": "2026-09-20",
        "auto_renews": False,
        "notice_days": 0,
        "annual_value": 47000,
    },
}

# How each vendor writes its own name (str.title() would print "Brightpath" and "Llc").
DISPLAY_NAMES = {
    "nimbus cloud services": "Nimbus Cloud Services",
    "brightpath security solutions": "BrightPath Security Solutions",
    "vertex networking group": "Vertex Networking Group",
    "alderwood office supplies": "Alderwood Office Supplies",
    "fixed-term consulting llc": "Fixed-Term Consulting LLC",
}


def _find(vendor: str) -> dict:
    """Accept 'Nimbus Cloud Services', 'nimbus-cloud-services' or 'Nimbus%20Cloud%20Services'."""
    key = unquote(vendor).replace("_", " ").strip().lower()
    if key not in CONTRACTS:
        key = key.replace("-", " ")  # slugs such as nimbus-cloud-services
    if key not in CONTRACTS:
        key = next((k for k in CONTRACTS if k.replace("-", " ") == key), key)  # fixed-term-consulting-llc
    if key not in CONTRACTS:
        known = ", ".join(DISPLAY_NAMES[name] for name in CONTRACTS)
        # ToolError reaches the client as isError: true, with this message for the model to read.
        raise ToolError(f"No contract found for {vendor!r}. Known vendors: {known}.")
    return CONTRACTS[key]


# --- Tools: actions the model can call -------------------------------------------------


@mcp.tool()
def list_vendors() -> list[str]:
    """List every vendor that has a contract on file."""
    return [DISPLAY_NAMES[name] for name in CONTRACTS]


@mcp.tool()
def check_contract_status(vendor_name: str) -> dict:
    """Look up the renewal terms of a vendor contract by vendor name."""
    return _find(vendor_name)


@mcp.tool()
async def summarize_contract_risk(vendor_name: str, ctx: Context) -> str:
    """Summarize a contract's renewal risk: notice deadline, auto-renewal and value."""
    await ctx.info(f"Looking up {vendor_name}...")  # log message the client sees mid-call
    c = _find(vendor_name)
    end = date.fromisoformat(c["end_date"])
    deadline = end - timedelta(days=c["notice_days"])
    days_left = (deadline - date.today()).days
    await ctx.info(f"Notice deadline is {deadline.isoformat()}")

    if not c["auto_renews"]:
        return f"{vendor_name}: low risk. It ends on {end} and does not renew by itself."
    if days_left < 0:
        return (
            f"{vendor_name}: the notice deadline ({deadline}) has passed, so the contract "
            f"renews automatically at ${c['annual_value']:,} a year unless the vendor agrees otherwise."
        )
    level = "HIGH" if days_left <= 30 else "MEDIUM"
    return (
        f"{vendor_name}: {level} risk. Give notice by {deadline} ({days_left} days left) "
        f"or it renews automatically at ${c['annual_value']:,} a year."
    )


@mcp.tool()
async def ask_client_llm_for_risk(vendor_name: str, ctx: Context) -> str | InputRequiredResult:
    """Ask the caller's own model for a one-sentence risk summary (Lab 7.2).

    MCP 2026-07-28 replaced server-initiated sampling with Multi Round-Trip Requests (MRTR):
    round 1 returns InputRequiredResult, the client runs the completion and calls again.
    """
    c = _find(vendor_name)
    if ctx.input_responses is None:  # round 1: ask the client for a completion
        await ctx.info("Round 1: asking the client's model for a completion")
        question = (
            f"Contract for {vendor_name}: ends {c['end_date']}, auto-renews: {c['auto_renews']}, "
            f"notice required: {c['notice_days']} days. In one sentence, state the renewal risk."
        )
        return InputRequiredResult(
            result_type="input_required",
            input_requests={
                "risk": CreateMessageRequest(
                    method="sampling/createMessage",
                    params=CreateMessageRequestParams(
                        messages=[SamplingMessage(role="user", content=TextContent(type="text", text=question))],
                        system_prompt="You are a concise contract risk analyst.",
                        max_tokens=120,
                    ),
                )
            },
        )

    # round 2: the client called again, with the answer under the same key
    await ctx.info("Round 2: received the client's completion")
    answer = ctx.input_responses.get("risk")
    if isinstance(answer, CreateMessageResult) and isinstance(answer.content, TextContent):
        return answer.content.text
    return "The client returned no completion."


# --- Resources: read-only data, addressed by URI ---------------------------------------


@mcp.resource("contract://{vendor_name}")
def get_contract_resource(vendor_name: str) -> dict:
    """A contract's raw terms. Address it by slug (contract://nimbus-cloud-services) or percent-encoding."""
    return _find(vendor_name)


# --- Prompts: reusable templates the user picks ----------------------------------------


@mcp.prompt()
def renewal_review_prompt(vendor_name: str) -> str:
    """Create a prompt for reviewing a contract's renewal risk."""
    return f"Review the renewal terms for {vendor_name} and flag any urgent action needed."


def main() -> None:
    p = argparse.ArgumentParser(description="Module 6 Contract Server")
    p.add_argument("--http", action="store_true", help="serve Streamable HTTP instead of stdio")
    p.add_argument("--host", default=os.getenv("MCP_HOST", "127.0.0.1"),
                   help="interface to bind (default 127.0.0.1; 0.0.0.0 exposes it to your network)")
    p.add_argument("--port", type=int, default=int(os.getenv("MCP_PORT", "8000")))
    p.add_argument("--allow-host", action="append", default=[], metavar="HOSTNAME",
                   help="extra Host header to accept, such as a tunnel hostname (repeatable)")
    args = p.parse_args()

    if not args.http:
        mcp.run()  # stdio: the client starts this process and talks over stdin/stdout
        return

    extra = {}
    if args.allow_host:
        # FastMCP 4 answers 421 Misdirected Request to unknown Host headers on a loopback bind.
        # localhost / 127.0.0.1 / ::1 always pass; these names are added to them.
        extra["allowed_hosts"] = args.allow_host
    mcp.run(transport="streamable-http", host=args.host, port=args.port, **extra)


if __name__ == "__main__":
    main()
