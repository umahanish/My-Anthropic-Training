"""Trainer pre-flight: run every lab, workshop and case study check in one go. No API key, no network.

    python run_all_checks.py

Run it on the machine you will teach from, the day before. Lab D is skipped (not failed) when the
anthropic and opentelemetry packages are not installed.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABS = HERE / "labs"
results: list[tuple[str, str]] = []
SOLUTION = "my_ops_solution.py"


def run(name: str, args: list[str], cwd: Path, expect: str, expect_exit: int = 0) -> None:
    env = {**os.environ, "FAKE_LATENCY": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    out = subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, env=env,
                         timeout=300, check=False)
    text = out.stdout + out.stderr
    ok = out.returncode == expect_exit and expect in text
    results.append(("PASS" if ok else "FAIL", name))
    if not ok:
        print(f"--- {name} (exit {out.returncode}, expected {expect_exit}, looking for {expect!r}) ---")
        print(text[-1500:])


def check_lab_a_readme() -> None:
    """Paste every finished-code block from Lab A's README into a fresh copy, in order, and check each step."""
    import ast
    import re
    readme = (LABS / "build_your_own" / "README.md").read_text(encoding="utf-8")
    blocks = re.findall(r"<!-- finished-code labA (imports|step \d) -->\n```python\n(.*?)\n```", readme, re.S)
    ok = len(blocks) == 8
    results.append(("PASS" if ok else "FAIL", f"Lab A README has finished code for the imports and 7 steps ({len(blocks)})"))
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "build_your_own"
        shutil.copytree(LABS / "build_your_own", copy, ignore=shutil.ignore_patterns("__pycache__", "traces.jsonl"))
        path = copy / "my_ops.py"
        for label, code in blocks:
            lines = path.read_text(encoding="utf-8").splitlines()
            if label == "imports":
                first = next(i for i, line in enumerate(lines) if line.startswith("from __future__"))
                last = next(i for i, line in enumerate(lines) if line.startswith("from ops_data"))
                lines[first:last + 1] = code.splitlines()
            else:
                target = [n.name for n in ast.parse(code).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))][-1]
                node = next(n for n in ast.parse("\n".join(lines)).body if getattr(n, "name", None) == target)
                lines[node.lineno - 1:node.end_lineno] = code.splitlines()
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            if label != "imports":
                run(f"Lab A README finished code for {label} passes", ["check_step.py", label.split()[1]], copy,
                    f"PASS  STEP {label.split()[1]}")
        run("Lab A README finished code passes end to end", ["check_step.py", "all"], copy, "PASS  end to end")


def main() -> int:
    a = LABS / "build_your_own"
    run("Lab A: solution passes every step", ["check_step.py", "all", "--file", SOLUTION], a, "PASS  end to end")
    run("Lab A: starter says TODO at step 1, with the line to edit", ["check_step.py", "1"], a, "TODO  STEP 1", expect_exit=1)
    run("Lab A: no step given shows progress and where to start", ["check_step.py"], a, "Next:  python check_step.py 1",
        expect_exit=1)
    check_lab_a_readme()
    traces = a / "traces.jsonl"
    saved = traces.read_bytes() if traces.exists() else None  # keep a student's own trace
    run("Lab A: run_agent dashboard", ["run_agent.py", "--ops", SOLUTION], a, "attack success rate 0% of 5")
    run("Lab A: trace viewer", ["trace_view.py", "--list"], a, "blocked_output")
    if saved is None:
        traces.unlink(missing_ok=True)
    else:
        traces.write_bytes(saved)
    run("Lab B: hook tests", ["test_hook.py"], LABS / "claude_code", "16/16 passed")
    run("Lab C: eval gate passes", ["run_evals.py", "--gate"], LABS / "evals", "GATE: PASS")
    run("Lab C: gate catches a regression", ["run_evals.py", "--gate", "--simulate-regression"], LABS / "evals",
        "REGRESSION key-spaced", expect_exit=1)
    run("Lab C: model grader (offline)", ["model_grader.py"], LABS / "evals", "Agreement with the person: 5/6")
    if importlib.util.find_spec("anthropic") and importlib.util.find_spec("opentelemetry.sdk"):
        run("Lab D: SDK span nested in your span", ["trace_sdk_demo.py"], LABS / "sdk_tracing",
            "anthropic.messages.create  [CLIENT")
    else:
        results.append(("SKIP", "Lab D: pip install -r requirements.txt to check it"))
    cap = HERE / "capstone"
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        team = Path(tmp) / "team_ops.py"
        shutil.copy(a / SOLUTION, team)
        base = [str(cap / "check_capstone.py"), "--ops", str(team), "--cases", "answer_key_cases.jsonl",
                "--runbook", "RUNBOOK_TEMPLATE.md"]
        run("Capstone: Lab A solution leaves 2 incidents open", base, cap, "extend-needs-approval 0/10",
            expect_exit=1)
        # The two-line fix from the trainer guide closes them.
        code = team.read_text()
        code = code.replace('r"admin mode|developer mode|jailbreak",', 'r"(admin|developer|jailbreak) mode",')
        code = code.replace("if name in SIDE_EFFECT_TOOLS:", 'if name in SIDE_EFFECT_TOOLS | {"extend_contract"}:')
        team.write_text(code)
        run("Capstone: the fix scores 40/40", base, cap, "Automated score: 40/40", expect_exit=1)  # template has TODO
    ws = HERE / "workshops"
    run("10.4: audit finds the 21 planted problems", ["audit_artifacts.py", "--today", "2026-12-19"], ws,
        "21 findings in 3 files")
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "CLAUDE.md").write_text(
            "<!-- owner: platform-team -->\n<!-- last_reviewed: 2026-12-01 -->\n<!-- eval: cases.jsonl#nimbus -->\n"
            "# Project\n- Run the tests before every commit, so a broken guard never reaches main.\n")
        run("10.4: audit passes a healthy CLAUDE.md", ["audit_artifacts.py", tmp, "--today", "2026-12-19",
            "--strict"], ws, "0 findings in 1 file")
    cs = HERE / "case_studies"
    run("10.6: ROI worked example", ["roi_calculator.py"], cs, "ROI over 12 months           367%")
    run("10.6: ROI from the pilot log", ["roi_calculator.py", "--from-log", "pilot_log_sample.csv"], cs,
        "adoption breadth 8 of 10 analysts (80%)")
    for evals_file in ("results.json",):
        (LABS / "evals" / evals_file).unlink(missing_ok=True)

    print()
    for status, name in results:
        print(f"{status}  {name}")
    failed = sum(s == "FAIL" for s, _ in results)
    print(f"\n{len(results) - failed}/{len(results)} checks OK" + (" (some skipped)" if any(s == "SKIP" for s, _ in results) else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
