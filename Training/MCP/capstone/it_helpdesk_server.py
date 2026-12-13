"""Capstone example: an IT helpdesk MCP server (the kind of server IT teams actually build).

It shows the design choices the capstone rubric asks for:
  - small, single-purpose tools with clear names and docstrings
  - typed inputs, with Literal for a fixed set of values (the model sees the allowed values)
  - read-only tools marked read_only_hint, and the one write tool marked as not destructive
  - readable ToolErrors instead of fake success
  - a resource for reference data and a prompt for a repeatable workflow

    python it_helpdesk_server.py            # stdio
    python it_helpdesk_server.py --http     # http://127.0.0.1:8000/mcp
    python test_helpdesk.py                 # in-memory test

Demo data only, held in memory: tickets you create disappear when the server stops.
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from typing import Literal

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

mcp = FastMCP(
    "IT Helpdesk",
    instructions="Search the IT knowledge base and look up or open helpdesk tickets. Demo data only.",
)

KB = {
    "KB-001": {"title": "Reset your VPN client", "tags": ["vpn", "network", "remote"],
               "body": "Quit the VPN client, delete the cached profile, sign in again with your SSO account."},
    "KB-002": {"title": "Outlook keeps asking for a password", "tags": ["outlook", "email", "password", "mfa"],
               "body": "Remove saved credentials in Credential Manager, then reopen Outlook and complete MFA."},
    "KB-003": {"title": "Printer shows offline", "tags": ["printer", "network"],
               "body": "Check the printer's IP in its menu, remove and re-add it using that IP."},
}

TICKETS: dict[str, dict] = {
    "INC-1001": {"title": "VPN drops every 10 minutes", "priority": "high", "status": "open",
                 "requester": "a.khan", "opened": "2026-12-10T08:14:00Z"},
    "INC-1002": {"title": "New starter needs a laptop", "priority": "medium", "status": "in_progress",
                 "requester": "hr.team", "opened": "2026-12-11T10:02:00Z"},
}

Priority = Literal["low", "medium", "high", "critical"]


@mcp.tool(annotations={"readOnlyHint": True})
def search_kb(query: str, max_results: int = 3) -> list[dict]:
    """Search the IT knowledge base by keywords. Returns article id, title and a short excerpt."""
    words = [w for w in query.lower().split() if len(w) > 2]
    if not words:
        raise ToolError("Give at least one keyword of 3 or more letters, e.g. 'vpn' or 'printer offline'.")
    scored = []
    for art_id, art in KB.items():
        text = " ".join([art["title"], art["body"], *art["tags"]]).lower()
        score = sum(text.count(w) for w in words)
        if score:
            scored.append((score, art_id, art))
    scored.sort(reverse=True)
    return [{"id": i, "title": a["title"], "excerpt": a["body"][:80]} for _, i, a in scored[:max_results]]


@mcp.tool(annotations={"readOnlyHint": True})
def get_ticket(ticket_id: str) -> dict:
    """Get one helpdesk ticket by its id, such as INC-1001."""
    ticket = TICKETS.get(ticket_id.strip().upper())
    if ticket is None:
        raise ToolError(f"No ticket {ticket_id!r}. Open tickets: {', '.join(TICKETS)}.")
    return {"id": ticket_id.strip().upper(), **ticket}


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
def create_ticket(title: str, priority: Priority, requester: str) -> dict:
    """Open a new helpdesk ticket. Use only when the user asks to raise a ticket."""
    if len(title.strip()) < 5:
        raise ToolError("The title is too short. Describe the problem in a few words.")
    ticket_id = f"INC-{1001 + len(TICKETS)}"
    TICKETS[ticket_id] = {"title": title.strip(), "priority": priority, "status": "open",
                          "requester": requester, "opened": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    return {"id": ticket_id, **TICKETS[ticket_id]}


@mcp.resource("kb://{article_id}")
def kb_article(article_id: str) -> str:
    """The full text of a knowledge base article, e.g. kb://KB-001"""
    art = KB.get(article_id.upper())
    if art is None:
        raise ToolError(f"No article {article_id!r}.")
    return f"# {art['title']}\n\n{art['body']}"


@mcp.prompt()
def triage_ticket(ticket_id: str) -> str:
    """Triage a ticket: find matching KB articles and suggest a first response."""
    return (f"Get ticket {ticket_id}, search the knowledge base for its problem, and write a short first "
            "response to the requester with the most relevant article. Say if it should be escalated.")


if __name__ == "__main__":
    if "--http" in sys.argv:
        port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8000
        mcp.run(transport="streamable-http", host="127.0.0.1", port=port)
    else:
        mcp.run()
