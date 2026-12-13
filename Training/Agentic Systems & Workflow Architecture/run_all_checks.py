"""Trainer pre-flight: run every lab offline and check its CHECKPOINT line. No API key, no cost.

    python run_all_checks.py           # mock mode and wire test for every lab, plus the capstone
    python run_all_checks.py --quick   # mock mode only

Mock mode replays a scripted Claude. The wire test sends every request through the real Anthropic SDK
to a local checker that rejects what the API would reject (old settings, bad schemas, small max_tokens).
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABS, CAPSTONE, MANAGED = HERE / "labs", HERE / "capstone", HERE / "managed_agents"

# (folder, script, extra args, text the output must contain)
CASES = [
    (LABS, "lab1_agent_loop.py", [], "answer matches: yes"),
    (LABS, "lab1_agent_loop.py", ["--max-steps", "1"], "STOPPED"),
    (LABS, "lab1_agent_loop.py", ["--break-tool"], "couldn't read"),
    (LABS, "lab2_prompt_chaining.py", [], "risk labels correct: 5/5"),
    (LABS, "lab2_prompt_chaining.py", ["--bad-input"], "GATE FAILED"),
    (LABS, "lab3_routing.py", [], "routes as expected: 6/6"),
    (LABS, "lab3_routing.py", ["--threshold", "0.5"], "routes as expected: 5/6"),
    (LABS, "lab4_parallelization.py", [], "voting majority YES at 100% agreement"),
    (LABS, "lab4_parallelization.py", ["--tricky"], "LOW AGREEMENT"),
    (LABS, "lab5_orchestrator_workers.py", [], "gate rejected 1 | workers correct 3/3"),
    (LABS, "lab5_orchestrator_workers.py", ["--no-gate"], "UNVERIFIED"),
    (LABS, "lab6_evaluator_optimizer.py", [], "passed: yes after 2 round(s)"),
    (LABS, "lab6_evaluator_optimizer.py", ["--rounds", "1"], "STOPPED after 1 round"),
    (LABS, "lab7_human_approval.py", ["--approve", "all"], "notices sent 2 | write calls 2 | every write passed"),
    (LABS, "lab7_human_approval.py", ["--approve", "none"], "notices sent 0 | write calls 2 | every write passed"),
    (CAPSTONE, "triage_solution.py", ["--approve", "all"], "classified 5/5 | P1 updates passing checks 2/2 | pages sent 2"),
]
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
    passed = sum(results)
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
