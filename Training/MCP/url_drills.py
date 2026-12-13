"""URL debugging drills (Lab 6.5): five MCP URLs, one server. Which ones work, and why not?

    python url_drills.py              # starts the server and prints the five URLs; Enter stops it
    python url_drills.py --answers    # same, and prints the answers too (trainers)
    python url_drills.py --self-test  # runs the checker on each URL and confirms the answers

In a second terminal, test each URL with the checker and write down the fix:

    python check_mcp_url.py <URL>
"""

from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def drills(port: int, dead_port: int) -> list[tuple[str, str, bool, str]]:
    """(label, url, should_pass, answer)"""
    base = f"http://127.0.0.1:{port}"
    return [
        ("A", f"{base}/", False, "404: no path. FastMCP serves MCP at /mcp."),
        ("B", f"{base}/sse", False, "404: /sse is the old, deprecated HTTP+SSE endpoint. Use /mcp."),
        ("C", f"http://127.0.0.1:{dead_port}/mcp", False,
         "Nothing is listening on that port. Copy the port from the server's startup line."),
        ("D", f"{base}/mcp/", True,
         "Works, with a WARN: the trailing slash gets a 307 redirect. Some clients won't follow it; drop the slash."),
        ("E", f"{base}/mcp", True, "Works. This is the server's real URL."),
    ]


def wait_for(port: int) -> bool:
    for _ in range(60):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            return True
        except OSError:
            time.sleep(0.3)
    return False


def self_test(items: list[tuple[str, str, bool, str]]) -> None:
    bad = 0
    for label, url, should_pass, _ in items:
        r = subprocess.run([PY, str(HERE / "check_mcp_url.py"), url], capture_output=True, text=True, timeout=90)
        ok = (r.returncode == 0) == should_pass
        bad += not ok
        print(f"[{'PASS' if ok else 'FAIL'}] drill {label}: {url} -> exit {r.returncode}")
    print(f"\n{len(items) - bad}/{len(items)} drills behave as the answers say")
    sys.exit(1 if bad else 0)


def main() -> None:
    port, dead_port = free_port(), free_port()
    server = subprocess.Popen([PY, str(HERE / "contract_server.py"), "--http", "--port", str(port)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        if not wait_for(port):
            sys.exit("The drill server did not start. Run: python contract_server.py --http, and read its error.")

        items = drills(port, dead_port)
        if "--self-test" in sys.argv:
            self_test(items)

        print("The drill server is running. Test each URL in a second terminal with:")
        print("    python check_mcp_url.py <URL>\n")
        for label, url, _, _ in items:
            print(f"  {label}. {url}")
        print("\nFor each one: does it work? If not, what is the fix?")
        if "--answers" in sys.argv:
            print("\nAnswers:")
            for label, _, _, answer in items:
                print(f"  {label}. {answer}")
        input("\nPress Enter to stop the drill server... ")
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    main()
