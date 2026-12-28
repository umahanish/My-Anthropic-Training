"""Trainer pre-flight for Lesson 7.9b (LangChain coding agent next to Claude Code).

    python run_all_checks.py

Builds a throwaway lab repository with setup_lab.py, confirms the starting point
(1 failing test, the starter token guard misses fine-grained tokens), then does
what a student does in the lab: fix on a fix/ branch, add tiers on a feature/
branch, merge both (locally, standing in for the GitHub merge). Proves
check_lab.py passes that and catches common mistakes, that the token patterns
behave as the lesson says, that no lesson file holds anything shaped like a real
token, and that links, the diagram and the optional workflow are sound.
No API key, no network, no Claude, nothing left behind.
"""
from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOLUTION = HERE / "solution"
DOCS = ["README.md", "LAB.md", "LANGCHAIN_LOCAL_RUN.md", "TRAINER_NOTES.md"]
LINK = re.compile(r"\]\(([^)\s]+)\)")
GIT_ID = ["-c", "user.name=Trainer", "-c", "user.email=t@example.com"]

sys.path.insert(0, str(HERE))
import check_lab  # noqa: E402  (local module, path set above)
import token_patterns  # noqa: E402

results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{': ' + detail if detail else ''}")


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *GIT_ID, *args], cwd=repo, check=True, capture_output=True, text=True)


def failing(repo: Path, *steps: int) -> list[str]:
    return [f"Step {s}: {msg}" for s in steps for ok, msg in check_lab.check(repo, s) if not ok]


def new_lab(root: Path, name: str) -> Path:
    dest = root / name
    subprocess.run([sys.executable, str(HERE / "setup_lab.py"), "--dest", str(dest)], check=True,
                   capture_output=True, text=True)
    git(dest, "remote", "add", "origin", "https://github.com/example/coding-agent-lab.git")
    return dest


def do_the_lab(lab: Path) -> None:
    """What a student and Claude Code end up with after Steps 2 to 7."""
    shutil.copy2(SOLUTION / "CLAUDE.md", lab / "CLAUDE.md")
    shutil.copytree(SOLUTION / ".claude", lab / ".claude", dirs_exist_ok=True)
    git(lab, "add", ".")
    git(lab, "commit", "-qm", "Add Claude Code set-up: CLAUDE.md, skill, guardrails")
    git(lab, "checkout", "-qb", "fix/allowance-boundary")
    module = lab / "baggage_fees.py"
    module.write_text(module.read_text(encoding="utf-8").replace("weight_kg >= FREE_ALLOWANCE_KG",
                                                                  "weight_kg > FREE_ALLOWANCE_KG"), encoding="utf-8")
    git(lab, "commit", "-qam", "Fix: a bag at exactly the allowance is free")
    git(lab, "checkout", "-q", "main")
    git(lab, "merge", "-q", "--no-ff", "fix/allowance-boundary", "-m", "Merge pull request #1")
    git(lab, "checkout", "-qb", "feature/frequent-flyer-tiers")
    shutil.copy2(SOLUTION / "baggage_fees.py", module)
    shutil.copy2(SOLUTION / "README.md", lab / "README.md")
    shutil.copy2(SOLUTION / "tests" / "test_tiers.py", lab / "tests" / "test_tiers.py")
    git(lab, "add", ".")
    git(lab, "commit", "-qm", "Add silver and gold baggage allowances")
    git(lab, "checkout", "-q", "main")
    git(lab, "merge", "-q", "--no-ff", "feature/frequent-flyer-tiers", "-m", "Merge pull request #2")


def check_start(root: Path) -> None:
    lab = new_lab(root, "fresh")
    passed, failed = check_lab.pytest_summary(lab)
    record("starting repository has the planned bug", (passed, failed) == (4, 1), f"{passed} passed, {failed} failed")
    bad = failing(lab, 4)
    record("starter token guard catches classic tokens only",
           not any("classic" in m for m in bad) and any("fine-grained" in m for m in bad))
    record("starter push limit already works", not any("push_limit allows" in m for m in bad))
    record("Steps 2, 3, 5, 6 and 7 fail on a fresh repository",
           all(failing(lab, s) for s in (2, 3, 5, 6, 7)))


def check_done(root: Path) -> Path:
    lab = new_lab(root, "done")
    do_the_lab(lab)
    bad = failing(lab, *check_lab.STEPS)
    record("check_lab.py all passes the reference answers", not bad, "; ".join(bad[:3]))
    proc = subprocess.run([sys.executable, str(HERE / "check_lab.py"), "all", "--path", str(lab)],
                          capture_output=True, text=True, check=False)
    record("check_lab.py command line exits 0 on the reference", proc.returncode == 0,
           (proc.stdout.strip().splitlines() or [""])[-1])
    return lab


def edit_json(path: Path, change) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _allow_pr(d):
    d["permissions"]["ask"].remove("Bash(gh pr create *)")
    d["permissions"]["allow"].append("Bash(gh pr create *)")


def _no_merge_deny(d):
    d["permissions"]["deny"].remove("Bash(gh pr merge *)")


def _guard_bash_only(d):
    d["hooks"]["PreToolUse"][0]["matcher"] = "Bash"


def _no_prompt_hook(d):
    del d["hooks"]["UserPromptSubmit"]


SETTINGS_MISTAKES = [
    ("pull request allowed instead of asked", _allow_pr, "pull request"),
    ("no deny rule on merge", _no_merge_deny, "gh pr merge"),
    ("token guard only on Bash", _guard_bash_only, "PreToolUse for Bash, Write and Edit"),
    ("token guard not on prompts", _no_prompt_hook, "UserPromptSubmit"),
]


def check_mistakes(done: Path, root: Path) -> None:
    for i, (label, change, needle) in enumerate(SETTINGS_MISTAKES):
        lab = root / f"mistake{i}"
        shutil.copytree(done, lab)
        edit_json(lab / ".claude" / "settings.json", change)
        bad = failing(lab, 4)
        record(f"checker catches: {label}", bool(bad) and all(needle in m for m in bad), "; ".join(bad))

    lab = root / "limit50"
    shutil.copytree(done, lab)
    hook = lab / ".claude" / "hooks" / "push_limit.py"
    hook.write_text(hook.read_text(encoding="utf-8").replace("MAX_PUSHES = 5", "MAX_PUSHES = 50"), encoding="utf-8")
    bad = failing(lab, 4)
    record("checker catches: push limit of 50", len(bad) == 1 and "6th" in bad[0], "; ".join(bad))

    lab = root / "leak"
    shutil.copytree(done, lab)
    (lab / "notes.txt").write_text(f"token: {token_patterns.fake('fine-grained')}\n", encoding="utf-8")
    git(lab, "add", "notes.txt")
    git(lab, "commit", "-qm", "oops")
    git(lab, "rm", "-q", "notes.txt")
    git(lab, "commit", "-qm", "remove the token again")
    bad = failing(lab, 7)
    record("checker catches: a token committed and then deleted (still in history)",
           len(bad) == 1 and "history" in bad[0], "; ".join(bad))

    lab = root / "unmerged"
    shutil.copytree(done, lab)
    git(lab, "reset", "-q", "--hard", "HEAD~1")
    bad = failing(lab, 7)
    record("checker catches: feature not merged into main", any("both merged" in m for m in bad))


def hook_pattern(path: Path) -> str:
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "TOKEN":
            return node.value.args[0].value
    return ""


def check_patterns() -> None:
    table = {kind: (blog, course) for kind, blog, course in token_patterns.table()}
    record("blog pattern catches classic tokens only",
           table["classic"][0] and not any(blog for kind, (blog, _) in table.items() if kind != "classic"))
    record("course pattern catches all five token kinds", all(course for _, course in table.values()))
    record("course pattern raises no false alarm on ordinary sentences",
           not any(token_patterns.matches(token_patterns.COURSE_PATTERN, t) for t in token_patterns.SAFE))
    record("solution hook uses exactly the course pattern",
           hook_pattern(SOLUTION / ".claude" / "hooks" / "token_guard.py") == token_patterns.COURSE_PATTERN)
    record("starter hook uses exactly the blog pattern",
           hook_pattern(HERE / "lab" / "starter" / ".claude" / "hooks" / "token_guard.py") == token_patterns.BLOG_PATTERN)
    record("starter and solution push limits are the same file",
           (HERE / "lab/starter/.claude/hooks/push_limit.py").read_bytes()
           == (SOLUTION / ".claude/hooks/push_limit.py").read_bytes())
    found = []
    for path in HERE.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".py", ".json", ".yml", ".svg", ".txt", ".ini"}:
            if re.search(token_patterns.COURSE_PATTERN, path.read_text(encoding="utf-8")):
                found.append(str(path.relative_to(HERE)))
    record("no lesson file holds anything shaped like a real token", not found, ", ".join(found))


def check_docs() -> None:
    broken = []
    for doc in DOCS:
        path = HERE / doc
        if not path.is_file():
            broken.append(f"{doc} missing")
            continue
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                broken.append(f"{doc} -> {target}")
    record("relative links resolve", not broken, "; ".join(broken))

    try:
        ET.parse(HERE / "images" / "side-by-side.svg")
        record("diagram is valid SVG", True)
    except (ET.ParseError, OSError) as err:
        record("diagram is valid SVG", False, str(err))

    readme = (HERE / "README.md").read_text(encoding="utf-8")
    local = (HERE / "LANGCHAIN_LOCAL_RUN.md").read_text(encoding="utf-8")
    record("README maps the blog's parts and says what doesn't carry over",
           all(w in readme for w in ("interrupt_on", "PIIMiddleware", "ToolCallLimitMiddleware",
                                     "What doesn't carry over", "```mermaid")))
    record("local-run guide records the Windows gotchas",
           all(w in local for w in ("LANGSMITH_ENDPOINT", "claude-sonnet-5-6", "LANGSMITH_WORKSPACE_ID",
                                    "HTTP 403", "LangSmith Plus", "ANTHROPIC_API_KEY")))
    workflow = (SOLUTION / ".github" / "workflows" / "pr-roundup.yml").read_text(encoding="utf-8")
    uses = re.findall(r"uses:\s*(\S+)", workflow)
    record("optional workflow pins every action to a full commit SHA",
           bool(uses) and all(re.search(r"@[0-9a-f]{40}$", u) for u in uses), ", ".join(uses))
    record("optional workflow is read-only", "contents: read" in workflow and ": write" not in workflow)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        check_start(root)
        done = check_done(root)
        check_mistakes(done, root)
    check_patterns()
    check_docs()
    passed = sum(ok for _, ok, _ in results)
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
