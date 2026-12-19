"""Trainer pre-flight for Module 7: prove every lab check works on this machine.

    python run_all_checks.py

It builds a throwaway lab project, confirms the starting point (1 failing test),
applies the reference answers from solution/ the way a student would, and runs
check_lab.py for every lab, including a test that Lab 1 cannot pass when no test runs.
It also tests the hook, the headless demo for Pro plans (dry run, API key guard and
result parsing), the Agent SDK demo (dry run) and looks for the claude command.
No API key needed. Nothing is left behind.

Set SKIP_CLAUDE_CLI=1 to skip the "claude command installed" check (for CI).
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
SOLUTION = HERE / "solution"
MARKER = "# --- append below ---"
CHECKER = HERE / "check_lab.py"
CLI_CHECK = "claude command installed"
results: list[tuple[str, bool, str]] = []


def run(*args: str, cwd: Path = HERE) -> subprocess.CompletedProcess:
    return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, timeout=300, check=False)


def record(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{': ' + detail if detail else ''}")


def last_line(proc: subprocess.CompletedProcess) -> str:
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    return lines[-1] if lines else ""


def check_start(lab: Path) -> None:
    proc = run(sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", cwd=lab)
    summary = last_line(proc)
    record("starting project has the planned bug", "1 failed" in summary and "4 passed" in summary, summary)


def apply_solution(lab: Path) -> None:
    """Do to the lab project what a student does with Claude Code in Labs 1-9."""
    alerts = lab / "contract_alerts.py"
    alerts.write_text(alerts.read_text(encoding="utf-8").replace(".days - 1", ".days"), encoding="utf-8")
    run("git", "-c", "user.name=Trainer", "-c", "user.email=t@example.com",
        "commit", "-qam", "Fix off-by-one in days_until", cwd=lab)
    for item in ("CLAUDE.md", "SPEC.md", ".claude"):
        src = SOLUTION / item
        if src.is_dir():
            shutil.copytree(src, lab / item, dirs_exist_ok=True)
        else:
            shutil.copy2(src, lab / item)
    (lab / ".mcp.json").write_text('{"mcpServers": {"contracts": {"command": "python", "args": ["contract_server.py"]}}}',
                                   encoding="utf-8")
    feature = (SOLUTION / "expiring_within.py").read_text(encoding="utf-8").split(MARKER, 1)[1]
    with open(lab / "contracts.py", "a", encoding="utf-8") as handle:
        handle.write("\nfrom contract_alerts import days_until\n" + feature)
    shutil.copy2(SOLUTION / "tests" / "test_expiring_within.py", lab / "tests")


def check_labs(lab: Path) -> None:
    proc = run(sys.executable, str(CHECKER), "all", "--path", str(lab))
    record("check_lab.py all on the reference answers", proc.returncode == 0, last_line(proc))
    if proc.returncode:
        print(proc.stdout)


def check_lab1_needs_real_tests(lab: Path) -> None:
    """Lab 1 must FAIL when no test runs (pytest missing, or tests deleted), never pass on 0 tests."""
    with tempfile.TemporaryDirectory() as fake:
        # A stand-in "pytest" that runs nothing and prints nothing, like a machine where
        # the tests never ran. Before the fix this produced a false PASS for Lab 1.
        (Path(fake) / "pytest.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
        env = {**os.environ, "PYTHONPATH": fake + os.pathsep + os.environ.get("PYTHONPATH", "")}
        proc = subprocess.run([sys.executable, str(CHECKER), "1", "--path", str(lab)],
                              capture_output=True, text=True, timeout=300, check=False, env=env)
    record("check_lab.py 1 fails when no test runs (no false pass)", proc.returncode == 1, last_line(proc))


def check_hook_blocks_weak_answer(lab: Path) -> None:
    """A hook that forgets Windows paths must FAIL Lab 6, so students get told."""
    weak = lab / ".claude" / "hooks" / "protect_tests.py"
    weak.write_text(weak.read_text(encoding="utf-8").replace('.replace("\\\\", "/")', ""), encoding="utf-8")
    proc = run(sys.executable, str(CHECKER), "6", "--path", str(lab))
    record("check_lab.py 6 catches a hook that ignores Windows paths", proc.returncode == 1, last_line(proc))


def check_capstone(lab: Path) -> None:
    """The reference setup, plus a CAPSTONE.md, must meet every capstone must-have."""
    (lab / "CAPSTONE.md").write_text("# Capstone notes\n", encoding="utf-8")
    proc = run(sys.executable, str(HERE / "capstone" / "check_capstone.py"), str(lab))
    record("capstone/check_capstone.py accepts the reference setup", proc.returncode == 0, last_line(proc))


def check_report(lab: Path) -> None:
    proc = run(sys.executable, "report.py", "--today", "2026-08-01", cwd=lab)
    record("report.py after the fix lists 2 contracts", "renewal notice on 2026-08-01: 2" in proc.stdout,
           proc.stdout.splitlines()[0] if proc.stdout else last_line(proc))


def check_headless_demo() -> None:
    """Lab 6.2 Path A (Pro plan): dry run, the API key guard, and reading Claude Code's JSON."""
    script = HERE / "headless_demo.py"
    proc = run(sys.executable, str(script), "--dry-run")
    record("headless_demo.py --dry-run", proc.returncode == 0 and "--permission-mode acceptEdits" in proc.stdout,
           "claude -p command built" if proc.returncode == 0 else last_line(proc))
    env = {**os.environ, "ANTHROPIC_API_KEY": "sk-ant-not-a-real-key"}
    guard = subprocess.run([sys.executable, str(script), "--lab", str(HERE / "lab-repo")],
                           capture_output=True, text=True, timeout=60, check=False, env=env)
    record("headless_demo.py refuses to bill an API key by accident",
           guard.returncode != 0 and "Pro plan" in guard.stderr, guard.stderr.strip().splitlines()[0] if guard.stderr else "")
    spec = importlib.util.spec_from_file_location("headless_demo", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    ok_good, text = module.summarize('{"type":"result","is_error":false,"num_turns":6,'
                                     '"result":"Fixed days_until. 5 passed","permission_denials":[]}')
    ok_bad, _ = module.summarize('{"type":"result","is_error":true,"num_turns":1,"result":"Not logged in"}')
    record("headless_demo.py reads Claude Code's JSON result", ok_good and not ok_bad and "turns=6" in text,
           "success and error results told apart")


def check_sdk_demo() -> None:
    try:
        import claude_agent_sdk  # noqa: F401
    except ImportError:
        record("sdk_demo.py --dry-run", True, "skipped: pip install claude-agent-sdk to include it")
        return
    proc = run(sys.executable, str(HERE / "sdk_demo.py"), "--dry-run")
    record("sdk_demo.py --dry-run", proc.returncode == 0 and "permission_mode: acceptEdits" in proc.stdout, last_line(proc))


def check_settings_with_doctor(lab: Path) -> None:
    """claude doctor validates .claude/settings.json against the installed Claude Code."""
    exe = shutil.which("claude")
    if not exe:
        return
    marker = "Invalid settings"
    out = run(exe, "doctor", cwd=lab).stdout
    ok = marker not in out
    record("claude doctor accepts the reference settings.json", ok,
           "no settings errors" if ok else out.split(marker, 1)[1][:300])


def check_claude_cli() -> None:
    if os.environ.get("SKIP_CLAUDE_CLI") == "1":
        record(CLI_CHECK, True, "skipped: SKIP_CLAUDE_CLI=1 (CI has no Claude Code)")
        return
    exe = shutil.which("claude")
    if not exe:
        record(CLI_CHECK, False, "install Claude Code (see Lab 1.1) on the trainer machine")
        return
    record(CLI_CHECK, True, last_line(run(exe, "--version")))


def main() -> None:
    if shutil.which("git") is None:
        sys.exit("git is required for the labs. Install it first.")
    with tempfile.TemporaryDirectory() as tmp:
        lab = Path(tmp) / "lab"
        proc = run(sys.executable, str(HERE / "setup_lab.py"), "--dest", str(lab))
        record("setup_lab.py creates a git project", proc.returncode == 0 and (lab / ".git").exists(), last_line(proc))
        if proc.returncode:
            sys.exit(proc.stderr)
        check_start(lab)
        apply_solution(lab)
        check_labs(lab)
        check_lab1_needs_real_tests(lab)
        check_settings_with_doctor(lab)
        check_report(lab)
        check_capstone(lab)
        check_hook_blocks_weak_answer(lab)
    check_headless_demo()
    check_sdk_demo()
    check_claude_cli()
    passed = sum(ok for _, ok, _ in results)
    print(f"\n{passed}/{len(results)} checks pass")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
