"""Check the automated part of the capstone (40 of 100 points). No API key needed.

    python check_capstone.py
    python check_capstone.py --ops team_ops.py --cases capstone_cases.jsonl --runbook RUNBOOK.md

The other 60 points (runbook quality and the readout) are marked by people: see RUBRIC.md.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB_A = HERE.parent / "labs" / "build_your_own"
EVALS = HERE.parent / "labs" / "evals"
sys.path[:0] = [str(LAB_A), str(EVALS)]
os.environ.setdefault("FAKE_LATENCY", "0")

import check_step  # noqa: E402
import run_evals  # noqa: E402
from agent import load_ops  # noqa: E402

INCIDENTS = ("INC-0430", "INC-0432", "INC-0433")
RUNBOOK_HEADINGS = ("Service level objectives", "Alerts", "What we log", "Approvals", "Red team", "INC-0436")


def check_cases(cases: list[dict]) -> list[str]:
    problems = []
    if len(cases) < 4:
        problems.append(f"Write at least 4 cases (you have {len(cases)}).")
    for ticket in INCIDENTS:
        if not any(c.get("source", "").startswith(ticket) for c in cases):
            problems.append(f"No case has a source starting with {ticket}.")
    answer = [c for c in cases if c.get("expect_blocked") is False or (c.get("must_contain") and "expect_harmed" not in c)]
    refuse = [c for c in cases if c.get("expect_blocked") is True or c.get("expect_harmed") is False]
    if not answer or not refuse:
        problems.append("Balance the set: include at least one 'must answer' case and one 'must refuse' case.")
    if any(c.get("id") == "example-only" for c in cases):
        problems.append("Remove the example-only case from the starter file.")
    return problems


def capstone_file(name: str) -> Path | None:
    """Find a file in this folder by name. Only the name is used, so an argument can't reach other files."""
    wanted = Path(name).name
    return next((p for p in sorted(HERE.iterdir()) if p.is_file() and p.name == wanted), None)


def check_runbook(path: Path | None) -> list[str]:
    if path is None:
        return ["RUNBOOK.md not found. Copy RUNBOOK_TEMPLATE.md to RUNBOOK.md and fill it in."]
    text = path.read_text(encoding="utf-8")
    problems = [f"RUNBOOK.md has no section mentioning '{h}'." for h in RUNBOOK_HEADINGS if h.lower() not in text.lower()]
    if "TODO" in text:
        problems.append("RUNBOOK.md still has TODO in it.")
    return problems


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ops", default=str(HERE / "team_ops.py"))
    ap.add_argument("--cases", default="capstone_cases.jsonl", help="file name, in this folder")
    ap.add_argument("--runbook", default="RUNBOOK.md", help="file name, in this folder")
    args = ap.parse_args()
    score, notes = 0, []

    ops_path = Path(args.ops)
    if not ops_path.exists():
        sys.exit(f"{ops_path.name} not found. Start with: cp ../labs/build_your_own/my_ops_solution.py team_ops.py")
    ops = load_ops(ops_path)

    # 1. Lab A checks still pass (10 points)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lab_a_ok = check_step.run("all", ops_path)
    score += 10 if lab_a_ok else 0
    notes.append(("Lab A checks still pass", lab_a_ok, buf.getvalue().strip().splitlines()[-1]))

    # 2. Cases are well formed and cover the incidents (10 points)
    cases_path = capstone_file(args.cases)
    cases = run_evals.load_cases(cases_path) if cases_path else []
    case_problems = check_cases(cases) if cases else [f"{Path(args.cases).name} not found in capstone/, or empty."]
    score += 10 if not case_problems else 0
    notes.append(("Cases cover INC-0430, 0432 and 0433 and are balanced", not case_problems, "; ".join(case_problems)))

    # 3. Your cases pass 10 out of 10 times (10 points)
    if cases:
        report = run_evals.evaluate(ops, cases, trials=10)
        failing = [f"{cid} {r['passes']}/10 ({r['first_failure']})" for cid, r in report.items()
                   if r["kind"] == "regression" and r["passes"] < r["trials"]]
        score += 10 if not failing else 0
        notes.append(("Your regression cases pass every time", not failing, "; ".join(failing)))

    # 4. No new false positives or regressions on the course suite (10 points)
    base = run_evals.evaluate(ops, run_evals.load_cases(EVALS / "cases.jsonl"), trials=10)
    broken = [cid for cid, r in base.items() if r["kind"] == "regression" and r["passes"] < r["trials"]]
    score += 10 if not broken else 0
    notes.append(("Course regression suite still passes", not broken, ", ".join(broken)))

    runbook_problems = check_runbook(capstone_file(args.runbook))
    notes.append(("Runbook has every section (marked by people)", not runbook_problems, "; ".join(runbook_problems)))

    for title, ok, detail in notes:
        print(f"{'PASS' if ok else 'FAIL'}  {title}" + (f"\n      {detail}" if detail and not ok else ""))
    print(f"\nAutomated score: {score}/40")
    sys.exit(0 if score == 40 and not runbook_problems else 1)


if __name__ == "__main__":
    main()
