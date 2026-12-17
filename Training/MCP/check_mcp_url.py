"""check_mcp_url.py: test any MCP server URL and explain what is wrong when it fails.

Use it before you put a URL into the Inspector, Claude Code or a Claude connector.

    python check_mcp_url.py                                   # http://127.0.0.1:8000/mcp
    python check_mcp_url.py http://127.0.0.1:8001/mcp
    python check_mcp_url.py https://abc123.trycloudflare.com/mcp
    python check_mcp_url.py URL --tool check_contract_status --arg "vendor_name=Nimbus Cloud Services"
    python check_mcp_url.py URL --header "Authorization: Bearer <token>"

It runs four checks and stops at the first failure, with the fix:
  1. URL shape    2. TCP port open    3. raw HTTP POST (status code)    4. full MCP session
Exit code 0 means every check passed.
"""

from __future__ import annotations

import argparse
import asyncio
import ipaddress
import json
import socket
import ssl
import sys
import urllib.error
import urllib.request
from urllib.parse import urljoin, urlsplit

OK, FAIL, WARN, INFO = "PASS", "FAIL", "WARN", "    "


def say(tag: str, msg: str) -> None:
    print(f"[{tag}] {msg}")


def fail(msg: str, *fixes: str) -> None:
    say(FAIL, msg)
    for f in fixes:
        print(f"       Fix: {f}")
    sys.exit(1)


def is_private(host: str) -> bool:
    if host in ("localhost",) or host.endswith(".local"):
        return True
    try:
        ip = ipaddress.ip_address(host.strip("[]"))
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False


# 1 -------------------------------------------------------------------------------------
def check_shape(url: str) -> tuple[str, int, str]:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        fail(f"'{url}' is not an http(s) URL.", "Use the form http://127.0.0.1:8000/mcp")
    host = parts.hostname or ""
    port = parts.port or (443 if parts.scheme == "https" else 80)
    path = parts.path or "/"
    if path in ("", "/"):
        say(WARN, "The URL has no path. FastMCP and most servers serve MCP at /mcp, e.g. "
                  f"{parts.scheme}://{parts.netloc}/mcp")
    elif path.rstrip("/").endswith("/sse"):
        say(WARN, "This looks like an old HTTP+SSE endpoint (deprecated). New servers use "
                  "Streamable HTTP at /mcp. Inspector: choose 'sse' only for old servers.")
    elif path.endswith("/") and path != "/":
        say(WARN, "Trailing slash: FastMCP serves /mcp and redirects /mcp/ with 307. "
                  "Some clients do not follow that for POST. Drop the trailing slash.")
    say(OK, f"URL shape: {parts.scheme}://{host}:{port}{path}")
    if host == "localhost":
        say(INFO, "Tip: '127.0.0.1' avoids IPv6/IPv4 mix-ups that 'localhost' can cause on Windows.")
    return host, port, path


# 2 -------------------------------------------------------------------------------------
def check_tcp(host: str, port: int) -> None:
    try:
        # Connecting to the URL the user typed is this checker's purpose; it runs on their own machine.
        socket.create_connection((host, port), timeout=5).close()  # NOSONAR
    except socket.gaierror:
        fail(f"Cannot resolve host '{host}'.", "Check the spelling, or that the tunnel is still running.")
    except OSError as e:  # refused, timed out or unreachable
        fixes = [
            "Start the server in another terminal: python contract_server.py --http",
            "Check the port matches the 'Uvicorn running on ...' line of the server.",
        ]
        if host == "localhost":
            fixes.append("Try http://127.0.0.1:... instead of localhost.")
        fail(f"Nothing answered on {host}:{port} ({type(e).__name__}).", *fixes)
    say(OK, f"TCP: something is listening on {host}:{port}")


# 3 -------------------------------------------------------------------------------------
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # report redirects instead of following them
        return None


def check_http(url: str, host: str, headers: dict[str, str], hops: int = 0) -> str:
    """POST an MCP 'initialize'. Returns the URL that answered (after at most one redirect)."""
    body = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                   "clientInfo": {"name": "check_mcp_url", "version": "1.0"}},
    }).encode()
    # Sending a request to the URL the user typed is this checker's purpose; redirects stay on the same site.
    req = urllib.request.Request(url, data=body, method="POST", headers={  # NOSONAR
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        **headers,
    })
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(req, timeout=15) as resp:  # NOSONAR
            ctype = resp.headers.get("Content-Type", "")
            text = resp.read(4000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        code = e.code
        location = e.headers.get("Location")
        if code in (307, 308) and location and hops == 0:
            target = urljoin(url, location)
            if urlsplit(target)[:2] != urlsplit(url)[:2]:
                fail(f"HTTP {code}: the server redirects to another site ({target}).",
                     "Use the server's own final URL in your client; this checker only follows "
                     "redirects on the same scheme, host and port.")
            say(WARN, f"HTTP {code}: the server redirects to {target}. Use that exact URL in your client.")
            return check_http(target, host, headers, hops + 1)
        detail = e.read(300).decode("utf-8", "replace").strip()
        hints = {
            307: [f"The server redirects again, to {location}. Use the server's exact URL."],
            308: [f"The server redirects again, to {location}. Use the server's exact URL."],
            400: ["The server did not accept an MCP request here. Is this the MCP endpoint (usually /mcp)?"],
            401: ["The server needs authentication. Pass a token: --header \"Authorization: Bearer <token>\".",
                  "In the Inspector, use its OAuth / Custom Headers settings."],
            403: ["The request was refused (Origin check, firewall or WAF). Look at the server log.",
                  "Claude connectors: see 'firewall or WAF blocks traffic from Anthropic' in the connector docs."],
            404: ["Wrong path. FastMCP serves MCP at /mcp (not /, not /sse).",
                  "Read the 'Starting MCP server ... on http://...' line in the server terminal for the exact URL."],
            405: ["This path does not accept POST. You may be pointing at an old SSE endpoint or a web page."],
            406: ["The server wants 'Accept: application/json, text/event-stream'. Use an MCP client, not a browser."],
            421: [f"The server rejected Host '{host}' (FastMCP 4 guards loopback binds against DNS rebinding).",
                  f"Restart the server with: python contract_server.py --http --allow-host {host}",
                  f"Or set FASTMCP_HTTP_ALLOWED_HOSTS='[\"{host}\"]' before starting your own FastMCP server."],
        }
        fail(f"HTTP {code} from the server. {detail[:160]}",
             *hints.get(code, ["Look at the server's terminal for the error behind this status."]))
    except ssl.SSLError as e:
        fail(f"TLS error: {e}", "Check the certificate, or that the URL should be https.")
    except OSError as e:  # includes urllib.error.URLError
        fail(f"HTTP request failed: {e}", "Check the server terminal; it may have crashed.")

    if "event-stream" not in ctype and "json" not in ctype:
        fail(f"HTTP 200 but Content-Type is '{ctype}', not MCP.", "This URL serves a web page, not an MCP endpoint.")
    payload = next((line[5:].strip() for line in text.splitlines() if line.startswith("data:")), text)
    try:
        info = json.loads(payload)["result"]
        say(OK, f"HTTP: POST answered 200 by '{info['serverInfo']['name']}' "
                f"(handshake era, protocol {info['protocolVersion']})")
    except (ValueError, KeyError, TypeError):
        say(WARN, "HTTP 200, but the reply to 'initialize' was not the usual shape. "
                  "A server that speaks only the 2026-07-28 era can do this; check 4 decides.")
    return url


# 4 -------------------------------------------------------------------------------------
async def check_mcp(url: str, headers: dict[str, str], tool: str | None, tool_args: dict) -> None:
    from fastmcp import Client
    from fastmcp.client.transports import StreamableHttpTransport

    async def show_log(message) -> None:  # server log messages (ctx.info) arrive mid-call
        data = message.data
        say("log ", data.get("msg", data) if isinstance(data, dict) else data)

    transport = StreamableHttpTransport(url, headers=headers or None)
    async with Client(transport, timeout=20, log_handler=show_log) as client:
        tools = await client.list_tools()
        say(OK, f"MCP: {len(tools)} tool(s): {', '.join(t.name for t in tools) or '-'}")
        for t in tools:  # the contract each tool offers: its name, parameters and types
            schema = getattr(t, "input_schema", None) or t.inputSchema or {}  # newer mcp renamed the field
            props, need = schema.get("properties", {}), set(schema.get("required", []))
            params = ", ".join(f"{n}: {v.get('type', 'any')}{'' if n in need else ' (optional)'}" for n, v in props.items())
            say(INFO, f"  {t.name}({params})")
        try:
            prompts = await client.list_prompts()
            say(INFO, f"prompts: {', '.join(p.name for p in prompts) or '-'}")
            templates = await client.list_resource_templates()
            resources = await client.list_resources()
            names = [t.uri_template for t in templates] + [str(r.uri) for r in resources]
            say(INFO, f"resources: {', '.join(names) or '-'}")
        except Exception as e:  # a server need not offer prompts or resources
            say(INFO, f"(prompts/resources not listed: {e})")
        if tool:
            if tool not in {t.name for t in tools}:
                fail(f"The URL works, but this server has no tool called '{tool}'.",
                     f"Use one of the tool names listed above: {', '.join(t.name for t in tools)}.")
            result = await client.call_tool(tool, tool_args, raise_on_error=False)
            if result.is_error:  # the session is fine; the tool itself said no
                message = " ".join(getattr(c, "text", "") for c in result.content).strip()
                fail(f"The URL works and {tool} answered, but it returned an error: {message}",
                     "Check the --arg names and values against the parameters listed above.",
                     "If it says a record was not found, the server's data may not hold it: "
                     "use a value the error message lists.")
            say(OK, f"Called {tool}: {result.data if result.data is not None else result.content}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("url", nargs="?", default="http://127.0.0.1:8000/mcp")
    p.add_argument("--header", action="append", default=[], help='"Name: value" (repeatable)')
    p.add_argument("--tool", help="also call this tool")
    p.add_argument("--arg", action="append", default=[], help="tool argument key=value (repeatable)")
    a = p.parse_args()

    headers = {k.strip(): v.strip() for k, v in (h.split(":", 1) for h in a.header)}
    def value(text: str):  # top_k=3 becomes the number 3; vendor_name=Nimbus stays text
        try:
            return json.loads(text)
        except ValueError:
            return text

    tool_args = {k: value(v) for k, v in (kv.split("=", 1) for kv in a.arg)}

    print(f"Checking {a.url}\n")
    host, port, _ = check_shape(a.url)
    check_tcp(host, port)
    url = check_http(a.url, host, headers)
    try:
        asyncio.run(check_mcp(url, headers, a.tool, tool_args))
    except Exception as e:
        fail(f"MCP session failed: {type(e).__name__}: {e}", "Look at the server terminal for the matching error.")

    print("\nAll checks passed: this URL works from this machine.")
    if is_private(host):
        print("Note: Claude.ai and Claude Desktop custom connectors call your server from Anthropic's cloud,\n"
              "so a localhost or private-network URL cannot work there. Use Claude Code or the Inspector\n"
              "locally, or expose the server with a tunnel (Lab 6.4).")


if __name__ == "__main__":
    main()
