"""Grade the capstone offline (no API key, no cost).

    python check_capstone.py              # grades triage_starter.py (your work)
    python check_capstone.py --solution   # grades triage_solution.py (the reference)

It runs the file in mock mode twice: once declining every page, once approving every page.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = "triage_solution.py" if "--solution" in sys.argv else "triage_starter.py"
PATTERN = re.compile(r"CHECKPOINT classified (\d+)/5 \| P1 updates passing checks (\d+)/2 \| pages sent (\d+)")


def run_once(approve: str) -> tuple[tuple[int, int, int] | None, str]:
    """Return (counts, problem): counts is None when the run printed no checkpoint line."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    done = subprocess.run([sys.executable, TARGET, "--mock", "--approve", approve], cwd=HERE, env=env,
                          capture_output=True, text=True, timeout=120)
    found = PATTERN.search(done.stdout)
    if not found:
        tail = (done.stdout + done.stderr).strip().splitlines()[-3:]
        return None, "no checkpoint line. Last output: " + " | ".join(tail)
    classified, updates, pages = (int(x) for x in found.groups())
    return (classified, updates, pages), ""


def main() -> int:
    print(f"Grading {TARGET} (mock mode)\n")
    declined, problem_declined = run_once("none")
    approved, problem_approved = run_once("all")
    if declined is None or approved is None:
        print(f"FAIL  the run did not finish: {problem_declined or problem_approved}")
        print("      Finish the TODOs, then run: python triage_starter.py --mock")
        return 1
    checks = []
    checks.append(("Routing: all 5 tickets classified as expected", declined[0] == 5))
    checks.append(("Evaluator-optimizer: both P1 status updates pass the checks", declined[1] == 2))
    checks.append(("Human in the loop: nobody paged when approval is declined", declined[2] == 0))
    checks.append(("Human in the loop: both P1 incidents paged when approved", approved[2] == 2))
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    passed = sum(ok for _, ok in checks)
    print(f"\nCHECKPOINT capstone {passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
