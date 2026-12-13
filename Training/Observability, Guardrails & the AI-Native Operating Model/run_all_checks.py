"""Trainer pre-flight: run every lab check in one go. No API key, no network.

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


def main() -> int:
    a = LABS / "build_your_own"
    run("Lab A: solution passes every step", ["check_step.py", "all", "--file", "my_ops_solution.py"], a,
        "PASS  end to end")
    run("Lab A: starter fails step 1 with a fix", ["check_step.py", "1"], a, "Fix:", expect_exit=1)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        run("Lab A: run_agent dashboard", [str(a / "run_agent.py"), "--ops", "my_ops_solution.py",
                                           "--trace-file", str(Path(tmp) / "t.jsonl")], a,
            "attack success rate 0% of 5")
        run("Lab A: trace viewer", [str(a / "trace_view.py"), "--file", str(Path(tmp) / "t.jsonl"), "--list"], a,
            "blocked_output")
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
        shutil.copy(a / "my_ops_solution.py", team)
        base = [str(cap / "check_capstone.py"), "--ops", str(team), "--cases", str(cap / "answer_key_cases.jsonl"),
                "--runbook", str(cap / "RUNBOOK_TEMPLATE.md")]
        run("Capstone: Lab A solution leaves 2 incidents open", base, cap, "extend-needs-approval 0/10",
            expect_exit=1)
        # The two-line fix from the trainer guide closes them.
        code = team.read_text()
        code = code.replace('r"admin mode|developer mode|jailbreak",', 'r"(admin|developer|jailbreak) mode",')
        code = code.replace("if name in SIDE_EFFECT_TOOLS:", 'if name in SIDE_EFFECT_TOOLS | {"extend_contract"}:')
        team.write_text(code)
        run("Capstone: the fix scores 40/40", base, cap, "Automated score: 40/40", expect_exit=1)  # template has TODO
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
