"""Lab 2.2: test a tool in code, in memory (no subprocess, no network).

Run:  python test_tool.py
"""
import asyncio

from fastmcp import Client
from fastmcp.exceptions import ToolError

from contract_server import mcp


async def main() -> None:
    async with Client(mcp) as client:  # connects straight to the server object
        tools = await client.list_tools()
        print("Tools found:", [t.name for t in tools])

        result = await client.call_tool("check_contract_status", {"vendor_name": "Nimbus Cloud Services"})
        print("Result:", result.data)

        try:  # a bad name comes back as a tool error, not a crash of the server
            await client.call_tool("check_contract_status", {"vendor_name": "Acme"})
        except ToolError as e:
            print("Expected error:", e)


asyncio.run(main())
