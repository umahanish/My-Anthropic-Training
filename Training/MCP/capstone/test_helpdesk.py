"""In-memory test of the capstone example: python test_helpdesk.py"""

import asyncio
import logging

from fastmcp import Client

from it_helpdesk_server import mcp

logging.getLogger("fastmcp").setLevel(logging.CRITICAL)  # hide the server's log for the planned error


async def main() -> None:
    async with Client(mcp) as client:
        tools = await client.list_tools()
        for t in tools:
            ro = t.annotations.read_only_hint if t.annotations else None
            print(f"Tool {t.name:14} read-only={ro}")
        print("search_kb   ->", (await client.call_tool("search_kb", {"query": "vpn keeps dropping"})).data)
        print("get_ticket  ->", (await client.call_tool("get_ticket", {"ticket_id": "inc-1001"})).data)
        new = await client.call_tool("create_ticket", {"title": "Printer on floor 3 offline",
                                                       "priority": "medium", "requester": "you"})
        print("create      ->", new.data["id"], new.data["status"])
        bad = await client.call_tool("create_ticket", {"title": "Laptop will not boot", "priority": "urgent", "requester": "you"},
                                     raise_on_error=False)
        print("bad priority-> isError:", bad.is_error)
        art = await client.read_resource("kb://KB-003")
        print("kb://KB-003 ->", art[0].text.splitlines()[0])
        p = await client.get_prompt("triage_ticket", {"ticket_id": "INC-1001"})
        print("prompt      ->", p.messages[0].content.text[:60] + "...")


if __name__ == "__main__":
    asyncio.run(main())
