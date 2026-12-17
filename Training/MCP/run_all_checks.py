"""Trainer pre-flight: run every Module 6 lab script and the URL test, and report PASS/FAIL.

Run before class on the machine (or image) students will use:

    python run_all_checks.py              # labs + HTTP server + URL checker + quick lab
    python run_all_checks.py --inspector  # also the MCP Inspector CLI (needs Node.js 22+)

Nothing here needs an API key or internet access (except npx fetching the Inspector).
"""
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable
SERVER = "contract_server.py"
INSPECTOR = "@modelcontextprotocol/inspector"
results: list[tuple[str, bool, str]] = []


def version_tuple(v: str) -> tuple[int, ...]:
    """'4.10.1' -> (4, 10, 1), so versions compare as numbers, not as text."""
    return tuple(int(x) for x in v.split(".")[:3] if x.isdigit())


def run(name: str, args: list[str], expect: str, timeout: int = 90, expect_fail: bool = False,
        cwd: Path = HERE) -> None:
    try:
        p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        out = p.stdout + p.stderr
        ok = (p.returncode != 0 if expect_fail else p.returncode == 0) and expect in out
        last = out.strip().splitlines()[-1] if out.strip() else ""
        results.append((name, ok, "" if ok else last[:150]))
    except subprocess.TimeoutExpired:
        results.append((name, False, f"timed out after {timeout}s"))


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for(port: int, seconds: float = 20) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return True
        except OSError:
            time.sleep(0.3)
    return False


def host_status(port: int, host_header: str) -> int:
    """POST an MCP initialize to 127.0.0.1 but claim another Host, as a tunnel would."""
    import json
    import urllib.error
    import urllib.request

    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "preflight", "version": "1"}}})
    req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp", data=body.encode(), method="POST", headers={
        "Host": host_header, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def check_host_guard() -> None:
    """Lab 6.4: a loopback server refuses a tunnel's Host (421) until --allow-host names it."""
    name = "demo.tunnel.example"
    for extra, want, label in (([], 421, "refuses unknown Host (421)"),
                               (["--allow-host", name], 200, "--allow-host lets the tunnel in")):
        port = free_port()
        srv = subprocess.Popen([PY, SERVER, "--http", "--port", str(port), *extra], cwd=HERE,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            got = host_status(port, f"{name}:{port}") if wait_for(port) else None
            if want == 421 and got == 200 and version_tuple(version("fastmcp")) < (4, 2, 2):
                # Older FastMCP 4 releases accept any Host header; the guard came in the 4.2 series.
                results.append((f"Lab 6.4 host guard: not enforced by fastmcp {version('fastmcp')}", True, ""))
                continue
            results.append((f"Lab 6.4 host guard: {label}", got == want, "" if got == want else f"got {got}"))
        finally:
            srv.terminate()
            srv.wait(timeout=10)


def check_http_labs() -> None:
    """Labs 5.1 to 6.2: start the server over HTTP and test it by URL."""
    port = free_port()
    url = f"http://127.0.0.1:{port}/mcp"
    server = subprocess.Popen([PY, SERVER, "--http", "--port", str(port)], cwd=HERE,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        if not wait_for(port):
            results.append(("Lab 5.1 HTTP server starts", False, "port never opened"))
            return
        results.append(("Lab 5.1 HTTP server starts", True, ""))
        run("Lab 5.2 http_client.py", [PY, "http_client.py", url], "Risk:")
        run("Lab 6.1 check_mcp_url.py", [PY, "check_mcp_url.py", url, "--tool", "check_contract_status",
                                          "--arg", "vendor_name=Nimbus Cloud Services"], "All checks passed")
        if "--inspector" in sys.argv:
            npx = shutil.which("npx")
            if not npx:
                results.append(("Lab 6.2 Inspector CLI", False, "npx not found: install Node.js 22+"))
            else:
                run("Lab 6.2 Inspector CLI (HTTP)", [npx, "-y", INSPECTOR, "--cli", url, "--method", "tools/list"],
                    "check_contract_status", timeout=240)
    finally:
        server.terminate()
        server.wait(timeout=10)


def check_quick_lab() -> None:
    """quick_lab/: both one-command servers, tested in memory, by URL, and by the agent (mock)."""
    ql = HERE / "quick_lab"
    run("Quick lab: contracts, in memory", [PY, "test_server.py"], "All checks passed", cwd=ql)
    run("Quick lab: travel, in memory", [PY, "test_server.py", "--lab", "travel"], "All checks passed", cwd=ql)
    cport, tport = free_port(), free_port()
    servers = [subprocess.Popen([PY, script, "--no-browser", "--port", str(port), *extra], cwd=ql,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
               for script, port, extra in (("mcp_lab.py", cport, ["--poisoned"]), ("travel_lab.py", tport, []))]
    curl, turl = f"http://127.0.0.1:{cport}/mcp", f"http://127.0.0.1:{tport}/mcp"
    try:
        if not (wait_for(cport) and wait_for(tport)):
            results.append(("Quick lab: servers start", False, "port never opened"))
            return
        page = subprocess.run([PY, "-c", f"import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:{cport}/').read()[:400])"],
                              capture_output=True, text=True, timeout=30)
        results.append(("Quick lab: test page served at /", "<html" in page.stdout.lower(), page.stderr[-150:]))
        run("Quick lab: contracts, by URL", [PY, "test_server.py", "--url", curl], "All checks passed", cwd=ql)
        run("Quick lab: travel, by URL", [PY, "test_server.py", "--lab", "travel", "--url", turl],
            "All checks passed", cwd=ql)
        run("Quick lab: check_mcp_url.py lists tool parameters", [PY, "check_mcp_url.py", curl, "--tool",
            "notice_deadline", "--arg", "vendor_name=Vertex"], "notice_deadline(vendor_name: string)")
        run("Quick lab: check_mcp_url.py names a tool error", [PY, "check_mcp_url.py", curl, "--tool", "get_contract",
            "--arg", "vendor_name=Acme"], "The URL works and get_contract answered", expect_fail=True)
        run("Quick lab: agent (mock) blocks the poisoned tool", [PY, "agent_call.py", "--mock", "--url", curl],
            "BLOCKED get_weather", cwd=ql)
        run("Quick lab: agent (mock) is hijacked with --no-scan", [PY, "agent_call.py", "--mock", "--no-scan",
            "--url", curl], "hijacked", cwd=ql)
        run("Quick lab: travel agent (mock) chains three tools", [PY, "agent_call.py", "--lab", "travel", "--mock",
            "--url", turl], "118.13", cwd=ql)
    finally:
        for server in servers:
            server.terminate()
            server.wait(timeout=10)


def main() -> None:
    try:
        fm = version("fastmcp")
    except PackageNotFoundError:
        sys.exit("fastmcp is not installed for this Python: python -m pip install -r requirements.txt")
    print(f"Python {sys.version.split()[0]}  fastmcp {fm}  mcp {version('mcp')}")
    if not fm.startswith("4."):
        print(f"WARNING: these labs target FastMCP 4.x; you have {fm}.")

    run("Lab 2.2 test_tool.py", [PY, "test_tool.py"], "Result: {'end_date'")
    run("Lab 3.1 test_resource.py", [PY, "test_resource.py"], "Slug ")
    run("Lab 4.2 list_all.py", [PY, "list_all.py"], "renewal_review_prompt")
    run("Lab 7.2 sampling_client.py", [PY, "sampling_client.py"], "Final answer:")
    run("Part B starter: checker runs and reports step 1", [PY, "build_your_own/check_step.py", "1"],
        "No tool named 'list_vendors'", expect_fail=True)
    run("Part B solution: steps 1-6 pass", [PY, "build_your_own/check_step.py", "all", "--file",
                                           "build_your_own/my_server_solution.py"], "All checked steps pass", timeout=180)
    run("Part D capstone example", [PY, "test_helpdesk.py"], "bad priority-> isError: True", cwd=HERE / "capstone")
    run("Lab 6.5 URL drills", [PY, "url_drills.py", "--self-test"], "5/5 drills", timeout=240)

    check_http_labs()

    check_quick_lab()

    check_host_guard()

    if "--inspector" in sys.argv and shutil.which("npx"):
        run("Lab 2.1 Inspector CLI (stdio)",
            [shutil.which("npx"), "-y", INSPECTOR, "--cli", PY, SERVER,
             "--method", "tools/list"], "check_contract_status", timeout=240)

    print()
    for name, ok, why in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  -> {why}" if why else ""))
    failed = sum(not ok for _, ok, _ in results)
    print(f"\n{len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    os.environ.setdefault("PYTHONWARNINGS", "ignore::DeprecationWarning")
    main()
