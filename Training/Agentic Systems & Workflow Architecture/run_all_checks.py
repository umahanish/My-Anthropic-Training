"""Trainer pre-flight: run every lab offline and check its CHECKPOINT line. No API key, no cost.

    python run_all_checks.py           # mock mode and wire test for every lab, plus the capstone
    python run_all_checks.py --quick   # mock mode only

Mock mode replays a scripted Claude. The wire test sends every request through the real Anthropic SDK
to a local checker that rejects what the API would reject (old settings, bad schemas, small max_tokens).
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABS, CAPSTONE, MANAGED = HERE / "labs", HERE / "capstone", HERE / "managed_agents"
MCP_LAB = HERE / "mcp_agent_lab"  # architecture lab on the Module 6 quick-lab MCP servers (needs fastmcp)

# script -> list of (extra args, text the output must contain)
LAB_CASES = {
    "lab1_agent_loop.py": [([], "answer matches: yes"), (["--max-steps", "1"], "STOPPED"),
                           (["--break-tool"], "couldn't read")],
    "lab2_prompt_chaining.py": [([], "risk labels correct: 5/5"), (["--bad-input"], "GATE FAILED")],
    "lab3_routing.py": [([], "routes as expected: 6/6"), (["--threshold", "0.5"], "routes as expected: 5/6")],
    "lab4_parallelization.py": [([], "voting majority YES at 100% agreement"), (["--tricky"], "LOW AGREEMENT")],
    "lab5_orchestrator_workers.py": [([], "gate rejected 1 | workers correct 3/3"), (["--no-gate"], "UNVERIFIED")],
    "lab6_evaluator_optimizer.py": [([], "passed: yes after 2 round(s)"), (["--rounds", "1"], "STOPPED after 1 round")],
    "lab7_human_approval.py": [(["--approve", "all"], "notices sent 2 | write calls 2 | every write passed"),
                               (["--approve", "none"], "notices sent 0 | write calls 2 | every write passed")],
}
CASES = [(LABS, script, args, expect) for script, cases in LAB_CASES.items() for args, expect in cases]
CASES.append((CAPSTONE, "triage_solution.py", ["--approve", "all"],
              "classified 5/5 | P1 updates passing checks 2/2 | pages sent 2"))
OTHER = [
    (MANAGED, "run_session.py", ["--dry-run"], "dry run printed 5 steps"),
    (CAPSTONE, "check_capstone.py", ["--solution"], "capstone 4/4 checks passed"),
]


def run(folder: Path, script: str, args: list[str], env_extra: dict) -> tuple[int, str]:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", **env_extra}
    env.pop("ANTHROPIC_API_KEY", None)  # make sure nothing can reach the real API
    done = subprocess.run([sys.executable, script, *args], cwd=folder, env=env, capture_output=True,
                          text=True, timeout=180, stdin=subprocess.DEVNULL)
    return done.returncode, done.stdout + done.stderr


def check(label: str, folder: Path, script: str, args: list[str], expect: str, env_extra: dict) -> bool:
    started = time.perf_counter()
    code, output = run(folder, script, args, env_extra)
    ok = code == 0 and expect in output
    detail = "" if ok else "  <- expected: " + expect + " | last line: " + (output.strip().splitlines() or [""])[-1]
    print(f"{'PASS' if ok else 'FAIL'}  {label:5} {script} {' '.join(args)}  ({time.perf_counter() - started:.1f}s){detail}")
    return ok


def main() -> int:
    results = []
    modes = [("mock", ["--mock"], {})]
    if "--quick" not in sys.argv:
        modes.append(("wire", [], {"LAB_WIRE_TEST": "1"}))
    for label, mode_args, env_extra in modes:
        for folder, script, args, expect in CASES:
            results.append(check(label, folder, script, [*mode_args, *args], expect, env_extra))
    for folder, script, args, expect in OTHER:
        results.append(check("other", folder, script, args, expect, {}))
    if importlib.util.find_spec("fastmcp") is None:
        print("SKIP  mcp   mcp_agent_lab/check_lab.py  (needs fastmcp: pip install -r ../MCP/requirements.txt)")
        if os.getenv("REQUIRE_ALL") == "1":
            results.append(False)
    else:
        for label, args in [("mcp", [])] + ([("mcp", ["--wire"])] if "--quick" not in sys.argv else []):
            results.append(check(label, MCP_LAB, "check_lab.py", args, "All checks passed.", {}))
    passed = sum(results)
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
