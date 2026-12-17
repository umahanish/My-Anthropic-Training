"""Shared plumbing for the quick-lab servers: the browser test page, a free port, and one-command start.

You don't need to edit this file. The interesting code is in mcp_lab.py and travel_lab.py.
"""
from __future__ import annotations

import argparse
import socket
import threading
import time
import webbrowser
from pathlib import Path

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse

HERE = Path(__file__).resolve().parent


def add_test_page(mcp: FastMCP, scenarios: list[dict]) -> None:
    """Serve the test page at / and its one-click scenarios at /scenarios, next to the MCP URL at /mcp."""

    @mcp.custom_route("/", methods=["GET"])
    async def test_page(request: Request) -> HTMLResponse:
        return HTMLResponse((HERE / "test_page.html").read_text(encoding="utf-8"))

    @mcp.custom_route("/scenarios", methods=["GET"])
    async def scenario_list(request: Request) -> JSONResponse:
        return JSONResponse(scenarios)


def pick_port(preferred: int) -> int:
    """The preferred port, or the next free one, so a busy port 8000 never stops the lab."""
    for port in range(preferred, preferred + 20):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise SystemExit(f"No free port between {preferred} and {preferred + 19}. Close other servers or use --port.")


def _open_when_ready(url: str, port: int) -> None:
    for _ in range(50):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                webbrowser.open(url)
                return
        except OSError:
            time.sleep(0.2)


def base_args(description: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--no-browser", action="store_true", help="don't open the test page automatically")
    return p


def serve(mcp: FastMCP, port: int, open_browser: bool, notes: list[str]) -> None:
    """Print the two URLs, open the test page, and run the server until Ctrl+C."""
    port = pick_port(port)
    page, url = f"http://127.0.0.1:{port}/", f"http://127.0.0.1:{port}/mcp"
    print("=" * 64)
    print(f"  {mcp.name}")
    print(f"  Test page : {page}")
    print(f"  MCP URL   : {url}")
    for line in notes:
        print(f"  {line}")
    print("  Stop with Ctrl+C")
    print("=" * 64, flush=True)
    if open_browser:
        threading.Thread(target=_open_when_ready, args=(page, port), daemon=True).start()
    # json_response + stateless: every call is one plain JSON request and reply, easy to read on the test page.
    mcp.run(transport="http", host="127.0.0.1", port=port, json_response=True, stateless_http=True, show_banner=False)
