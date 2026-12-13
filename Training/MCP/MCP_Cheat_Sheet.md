# MCP Cheat Sheet (FastMCP 4)

## A complete server
```python
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

mcp = FastMCP("My Server")

@mcp.tool()                                   # an action the model calls
def get_item(item_id: str) -> dict:
    """Get one item by its id. Use when the user names a specific item."""
    if item_id not in DATA:
        raise ToolError(f"No item {item_id!r}. Known: {', '.join(DATA)}")   # isError: true
    return DATA[item_id]

@mcp.tool(annotations={"readOnlyHint": True})  # tell hosts it changes nothing
def list_items() -> list[str]:
    """List all item ids."""
    return list(DATA)

@mcp.resource("item://{item_id}")              # read-only data with an address
def item_resource(item_id: str) -> dict:
    """An item's raw record."""
    return DATA[item_id]

@mcp.prompt()                                  # a template the user picks
def review(item_id: str) -> str:
    """Review an item."""
    return f"Review item {item_id} and list any problems."

if __name__ == "__main__":
    mcp.run()                                                           # stdio
    # mcp.run(transport="streamable-http", host="127.0.0.1", port=8000) # URL: http://127.0.0.1:8000/mcp
```
Fixed choices: `priority: Literal["low", "medium", "high"]`. Optional input: `limit: int = 10`.

## Test it
```python
import asyncio
from fastmcp import Client

async def main():
    async with Client(mcp) as c:                          # in memory (or "http://127.0.0.1:8000/mcp")
        print([t.name for t in await c.list_tools()])
        r = await c.call_tool("get_item", {"item_id": "A1"})
        print(r.data)
        bad = await c.call_tool("get_item", {"item_id": "nope"}, raise_on_error=False)
        print(bad.is_error)

asyncio.run(main())        # in Jupyter: await main()
```

## Commands
| Do this | Command |
|---|---|
| Inspector, stdio | `npx @modelcontextprotocol/inspector python server.py` |
| Inspector, URL | `npx @modelcontextprotocol/inspector --transport http --server-url http://127.0.0.1:8000/mcp` |
| Inspector, scripted | `npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --method tools/list` |
| Test a URL and get the fix | `python check_mcp_url.py http://127.0.0.1:8000/mcp` |
| Claude Code, URL | `claude mcp add --transport http NAME http://127.0.0.1:8000/mcp` |
| Claude Code, stdio | `claude mcp add --transport stdio NAME -- python server.py` |
| Claude Code, check / remove | `claude mcp list` · `claude mcp remove NAME` · `/mcp` inside Claude |
| Public URL for a connector | `cloudflared tunnel --url http://127.0.0.1:8000` and start the server with `--allow-host <tunnel host>` |

## URL quick fixes
`/mcp`, not `/` or `/sse` · no trailing slash · copy the port from the startup line · `127.0.0.1` beats `localhost` on Windows · a browser GET answers `400 Missing session ID` (normal) · `421` = add `--allow-host` · Claude.ai can't reach localhost: tunnel it

## Good tool design
Small, single-purpose tools · names a colleague understands · docstrings that say **when** to use the tool · typed inputs · `ToolError` with the next step · read-only by default · never return secrets · authentication before any public URL
