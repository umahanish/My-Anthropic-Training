"""Trainer self-check for the MCP architecture lab. No API key needed.

Starts both MCP lab servers (contracts and travel) on free ports, then runs every part of
architecture_lab.py in --mock mode against them by URL, including the approval and rogue paths.

    python check_lab.py           # prints PASS/FAIL per run, exit code 0 when everything passes
    python check_lab.py --wire    # same runs through the real Anthropic SDK and a local request checker
                                  # (needs pip install anthropic; still no key, no network, no cost)
"""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUICK_LAB = HERE.parent.parent / "MCP" / "quick_lab"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start(script: str, port: int) -> subprocess.Popen:
    proc = subprocess.Popen([sys.executable, script, "--port", str(port), "--no-browser"], cwd=QUICK_LAB,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/scenarios", timeout=1)
            return proc
        except OSError:
            if proc.poll() is not None:
                raise SystemExit(f"[FAIL] {script} did not start: {proc.stderr.read()[-400:]}")
            time.sleep(0.25)
    proc.kill()
    raise SystemExit(f"[FAIL] {script} did not answer on port {port}")


def main() -> int:
    cport, tport = free_port(), free_port()
    servers = [start("mcp_lab.py", cport), start("travel_lab.py", tport)]
    urls = ["--contracts-url", f"http://127.0.0.1:{cport}/mcp", "--travel-url", f"http://127.0.0.1:{tport}/mcp"]
    runs = [("Part 1 single agent", ["--part", "1"]),
            ("Part 2 planner and parallel workers", ["--part", "2"]),
            ("Part 3 orchestrator and specialists", ["--part", "3"]),
            ("Part 4 retries + approval granted", ["--part", "4", "--approve", "yes"]),
            ("Part 4 retries + approval declined", ["--part", "4", "--approve", "no"]),
            ("Part 4 rogue agent stopped by budget", ["--part", "4", "--rogue"])]
    wire = "--wire" in sys.argv
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    env.pop("ANTHROPIC_API_KEY", None)  # never reach the real API from a check
    if wire:
        env["LAB_WIRE_TEST"] = "1"
    mode = [] if wire else ["--mock"]
    failed = 0
    try:
        for name, args in runs:
            out = subprocess.run([sys.executable, "architecture_lab.py", *mode, *args, *urls], cwd=HERE, env=env,
                                 capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
            ok = out.returncode == 0 and "CHECKPOINT" in out.stdout and ": NO" not in out.stdout
            failed += not ok
            print(f"[{'PASS' if ok else 'FAIL'}] {name}{' (wire)' if wire else ''}")
            if not ok:
                print((out.stdout + out.stderr)[-1500:])
    finally:
        for p in servers:
            p.terminate()
    print("\nAll checks passed." if not failed else f"\n{failed} check(s) failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
