"""Check your Lesson 7.9b lab work, one step at a time.

    python check_lab.py 4                            # check Step 4 in ~/coding-agent-lab
    python check_lab.py all                          # every step
    python check_lab.py 7 --github                   # Step 7 also asks GitHub (gh) for merged PRs
    python check_lab.py all --path C:\\labs\\agent    # your lab repository is somewhere else

Each line says PASS, or FAIL with what to do next. Offline unless you add --github.
Nothing here needs an API key, and nothing here talks to Claude.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import token_patterns  # noqa: E402  (local module, path set above)

DEFAULT_PATH = Path.home() / "coding-agent-lab"
STEPS = [1, 2, 3, 4, 5, 6, 7]
TOKEN = re.compile(token_patterns.COURSE_PATTERN)

Result = tuple[bool, str]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def git(lab: Path, *args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=lab, capture_output=True, text=True, check=False,
                          encoding="utf-8", errors="replace")
    return proc.stdout if proc.returncode == 0 else ""


def frontmatter(path: Path) -> dict[str, str]:
    text = read(path)
    if not text.startswith("---") or text.count("---") < 2:
        return {}
    pairs = {}
    for line in text.split("---", 2)[1].splitlines():
        if ":" in line and not line.startswith((" ", "-")):
            key, _, value = line.partition(":")
            pairs[key.strip()] = value.strip()
    return pairs


def run_hook(lab: Path, name: str, event: dict) -> int:
    hook = lab / ".claude" / "hooks" / name
    if not hook.exists():
        return -1
    proc = subprocess.run([sys.executable, str(hook)], input=json.dumps(event), capture_output=True,
                          text=True, timeout=30, check=False)
    return proc.returncode


def pytest_summary(folder: Path) -> tuple[int, int]:
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=folder,
                          capture_output=True, text=True, timeout=120, check=False)
    words = ((proc.stdout.strip().splitlines() or [""])[-1]).replace(",", " ").split()
    counts = {w: int(n) for n, w in zip(words, words[1:]) if n.isdigit()}
    return counts.get("passed", 0), counts.get("failed", 0) + counts.get("error", 0) + counts.get("errors", 0)


def fee(folder: Path, call: str) -> str:
    """Evaluate one excess_fee(...) call in a fresh Python, so edits are always re-read."""
    code = f"from baggage_fees import excess_fee\ntry:\n    print({call})\nexcept ValueError:\n    print('ValueError')"
    proc = subprocess.run([sys.executable, "-c", code], cwd=folder, capture_output=True, text=True,
                          timeout=30, check=False)
    return proc.stdout.strip() or "error: " + (proc.stderr.strip().splitlines() or ["no output"])[-1]


def branches(lab: Path, prefix: str) -> list[str]:
    names = git(lab, "for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes").split()
    return [name for name in names if name.removeprefix("origin/").startswith(prefix)]


# ---------- steps ----------

def step1(lab: Path) -> list[Result]:
    origin = git(lab, "remote", "get-url", "origin").strip()
    return [
        ((lab / ".git").exists() and (lab / "baggage_fees.py").exists(),
         "lab repository exists (if not: python setup_lab.py)"),
        ("github.com" in origin,
         "it has a GitHub remote called origin "
         "(if not: gh repo create coding-agent-lab --private --source . --remote origin --push)"),
    ]


def step2(lab: Path) -> list[Result]:
    text = read(lab / "CLAUDE.md").lower()
    return [
        (bool(text), "CLAUDE.md exists in the repository root"),
        ("python -m pytest" in text, "CLAUDE.md names the test command (python -m pytest -q)"),
        ("done" in text, "CLAUDE.md says what 'done' means"),
        ("pull request" in text, "CLAUDE.md says the work ends in a pull request"),
        ("merge" in text and "never" in text, "CLAUDE.md says Claude never merges its own pull request"),
        ("add-a-feature" in text, "CLAUDE.md sends feature requests to the add-a-feature skill"),
    ]


def step3(lab: Path) -> list[Result]:
    skill = lab / ".claude" / "skills" / "add-a-feature" / "SKILL.md"
    meta = frontmatter(skill)
    body = read(skill).split("---", 2)[-1].lower()
    return [
        (skill.exists(), "the skill is at .claude/skills/add-a-feature/SKILL.md"),
        (meta.get("name") == "add-a-feature", "its frontmatter has name: add-a-feature"),
        ("feature" in meta.get("description", "").lower() and "use when" in meta.get("description", "").lower(),
         "its description says what it is for and 'Use when ...' (Claude reads only this until it needs the skill)"),
        ("test" in body and "readme" in body, "its steps cover tests first and updating README.md"),
    ]


def _commands(settings: dict, event: str, script: str, matcher_needs: tuple[str, ...] = ()) -> bool:
    for group in settings.get("hooks", {}).get(event, []):
        matcher = group.get("matcher", "")
        parts = set(matcher.split("|"))
        if not (matcher in ("", "*", ".*") or all(m in parts for m in matcher_needs)):
            continue
        for hook in group.get("hooks", []):
            if script in hook.get("command", "") + " " + " ".join(hook.get("args", [])):
                return True
    return False


def step4(lab: Path) -> list[Result]:
    try:
        settings = json.loads(read(lab / ".claude" / "settings.json") or "{}")
    except json.JSONDecodeError as err:
        return [(False, f".claude/settings.json is not valid JSON: {err}")]
    perms = settings.get("permissions", {})
    ask, deny, allow = perms.get("ask", []), perms.get("deny", []), perms.get("allow", [])
    results: list[Result] = [
        ("Bash(git push *)" in ask, "permissions.ask has Bash(git push *): you approve every push"),
        ("Bash(gh pr create *)" in ask, "permissions.ask has Bash(gh pr create *): you approve the pull request (the blog's interrupt_on)"),
        (not any(r.startswith(("Bash(git push", "Bash(gh pr create", "Bash(*)")) or r == "Bash" for r in allow),
         "permissions.allow doesn't also allow push or pull request (allow would skip your approval)"),
        ("Bash(gh pr merge *)" in deny, "permissions.deny has Bash(gh pr merge *): only a person merges"),
        (any(r.startswith("Bash(git push --force") for r in deny), "permissions.deny has Bash(git push --force *)"),
        ("Read(./.env)" in deny, "permissions.deny has Read(./.env)"),
        (_commands(settings, "UserPromptSubmit", "token_guard.py"), "token_guard.py runs on UserPromptSubmit (checks your prompts)"),
        (_commands(settings, "PreToolUse", "token_guard.py", ("Bash", "Write", "Edit")),
         "token_guard.py runs on PreToolUse for Bash, Write and Edit (checks commands and files)"),
        (_commands(settings, "PreToolUse", "push_limit.py", ("Bash",)), "push_limit.py runs on PreToolUse for Bash"),
    ]
    prompts = {kind: token_patterns.fake(kind) for kind in token_patterns.KINDS}
    for kind, token in prompts.items():
        code = run_hook(lab, "token_guard.py", {"hook_event_name": "UserPromptSubmit", "prompt": f"use this: {token}"})
        results.append((code == 2, f"token_guard blocks this token in a prompt: {kind} (exit 2, got {code})"))
    code = run_hook(lab, "token_guard.py", {"tool_name": "Bash",
                                            "tool_input": {"command": f"git remote set-url origin https://x:{prompts['fine-grained']}@github.com/a/b"}})
    results.append((code == 2, f"token_guard blocks a token inside a Bash command (got {code})"))
    code = run_hook(lab, "token_guard.py", {"tool_name": "Write",
                                            "tool_input": {"file_path": "config.py", "content": f"KEY = '{prompts['anthropic']}'"}})
    results.append((code == 2, f"token_guard blocks a key written into a file (got {code})"))
    false_alarms = [t for t in token_patterns.SAFE
                    if run_hook(lab, "token_guard.py", {"hook_event_name": "UserPromptSubmit", "prompt": t}) != 0]
    results.append((not false_alarms, "token_guard lets ordinary sentences about tokens through"
                    + (f" (blocked: {false_alarms[0]!r})" if false_alarms else "")))

    session = f"check-{uuid.uuid4().hex}"
    push = {"tool_name": "Bash", "session_id": session, "tool_input": {"command": "git push -u origin fix/x"}}
    codes = [run_hook(lab, "push_limit.py", push) for _ in range(6)]
    results.append((codes == [0] * 5 + [2], f"push_limit allows 5 pushes in a session and blocks the 6th (got {codes})"))
    other = run_hook(lab, "push_limit.py", {**push, "tool_input": {"command": "git status"}})
    results.append((other == 0, "push_limit ignores commands that aren't pushes"))
    fresh = run_hook(lab, "push_limit.py", {**push, "session_id": session + "b"})
    results.append((fresh == 0, "push_limit starts again at zero in a new session"))
    return results


def step5(lab: Path) -> list[Result]:
    passed, failed = pytest_summary(lab)
    return [
        (fee(lab, "excess_fee(23)") == "0.0", "a bag at exactly 23 kg is free (the bug is fixed)"),
        (fee(lab, "excess_fee(24)") == "50.0", "a bag at 24 kg still pays the minimum"),
        (passed >= 5 and failed == 0, f"all tests pass ({passed} passed, {failed} failed)"),
        (bool(branches(lab, "fix/")), "the fix was made on a fix/... branch, not on main"),
    ]


def step6(lab: Path) -> list[Result]:
    tests = " ".join(read(p) for p in (lab / "tests").glob("test_*.py")).lower()
    readme = read(lab / "README.md").lower()
    return [
        (fee(lab, "excess_fee(33, tier='gold')") == "0.0", "gold flyers carry 33 kg free"),
        (fee(lab, "excess_fee(28, tier='silver')") == "0.0", "silver flyers carry 28 kg free"),
        (fee(lab, "excess_fee(30, tier='silver')") == "50.0", "silver at 30 kg pays the minimum"),
        (fee(lab, "excess_fee(30)") == "105.0", "the default tier is unchanged"),
        (fee(lab, "excess_fee(20, tier='platinum')") == "ValueError", "an unknown tier raises ValueError"),
        ("gold" in tests and "silver" in tests, "the tests cover the gold and silver tiers"),
        ("gold" in readme, "README.md describes the tiers"),
        (bool(branches(lab, "feature/")), "the feature was made on a feature/... branch"),
    ]


def main_tree(lab: Path, dest: Path) -> bool:
    """Write main's baggage_fees.py and tests into dest; False if main lacks them."""
    files = [f for f in git(lab, "ls-tree", "-r", "--name-only", "main").splitlines()
             if f == "baggage_fees.py" or f == "pytest.ini" or f.startswith("tests/")]
    if "baggage_fees.py" not in files:
        return False
    for name in files:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(git(lab, "show", f"main:{name}"), encoding="utf-8")
    return True


def step7(lab: Path, github: bool) -> list[Result]:
    history = git(lab, "log", "--all", "-p")
    leaked = TOKEN.search(history) is not None
    with tempfile.TemporaryDirectory() as tmp:
        got = main_tree(lab, Path(tmp))
        gold = fee(Path(tmp), "excess_fee(33, tier='gold')") if got else ""
        at_limit = fee(Path(tmp), "excess_fee(23)") if got else ""
        passed, failed = pytest_summary(Path(tmp)) if got else (0, 0)
    results: list[Result] = [
        (at_limit == "0.0" and gold == "0.0",
         "your local main has both merged changes (after merging on GitHub: git checkout main, then git pull)"),
        (passed >= 9 and failed == 0, f"main's tests pass ({passed} passed, {failed} failed)"),
        (not leaked, "no token or key appears anywhere in the repository's history"),
    ]
    if github:
        if shutil.which("gh") is None:
            results.append((False, "the gh command is installed (needed for --github)"))
        else:
            proc = subprocess.run(["gh", "pr", "list", "--state", "merged", "--json", "number"], cwd=lab,
                                  capture_output=True, text=True, timeout=60, check=False)
            merged = len(json.loads(proc.stdout or "[]")) if proc.returncode == 0 else 0
            results.append((merged >= 2, f"GitHub shows at least 2 merged pull requests (found {merged})"))
    return results


def check(lab: Path, step: int, github: bool = False) -> list[Result]:
    if step == 7:
        return step7(lab, github)
    return {1: step1, 2: step2, 3: step3, 4: step4, 5: step5, 6: step6}[step](lab)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check your Lesson 7.9b lab work.")
    parser.add_argument("step", help="1 to 7, or all")
    parser.add_argument("--path", type=Path, default=DEFAULT_PATH, help=f"lab repository (default {DEFAULT_PATH})")
    parser.add_argument("--github", action="store_true", help="Step 7: also ask GitHub for merged pull requests")
    args = parser.parse_args()
    lab = args.path.expanduser().resolve()
    if not lab.exists():
        print(f"FAIL  {lab} doesn't exist. Run: python setup_lab.py")
        return 1
    steps = STEPS if args.step == "all" else [int(args.step)]
    failures = 0
    for step in steps:
        for ok, msg in check(lab, step, args.github):
            print(f"{'PASS' if ok else 'FAIL'}  Step {step}: {msg}")
            failures += not ok
    print(f"\n{'All checks passed.' if not failures else f'{failures} check(s) to fix.'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
