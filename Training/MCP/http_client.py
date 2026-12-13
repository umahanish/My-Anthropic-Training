"""Lab 5.2: call the server over Streamable HTTP, by URL.

Start the server first, in another terminal:   python contract_server.py --http
Then run:                                       python http_client.py [URL]

Default URL: http://127.0.0.1:8000/mcp
"""
import asyncio
import sys

from fastmcp import Client

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/mcp"


async def show_log(message) -> None:  # ctx.info() messages arrive while the tool runs
    print("  [server log]", message.data.get("msg") if isinstance(message.data, dict) else message.data)


async def main() -> None:
    # A URL instead of a server object is the only change from the in-memory test.
    async with Client(URL, log_handler=show_log) as client:
        print("Connected to", URL)
        print("Tools:", [t.name for t in await client.list_tools()])
        result = await client.call_tool("check_contract_status", {"vendor_name": "Nimbus Cloud Services"})
        print("Result:", result.data)
        result = await client.call_tool("summarize_contract_risk", {"vendor_name": "Nimbus Cloud Services"})
        print("Risk:  ", result.data)


try:
    asyncio.run(main())
except Exception as e:  # turn a long traceback into one line students can act on
    print(f"Could not use {URL}: {type(e).__name__}: {e}")
    print("Run 'python check_mcp_url.py " + URL + "' to see why.")
    sys.exit(1)
