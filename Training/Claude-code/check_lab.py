"""Check your Module 7 lab work, one lab at a time.

    python check_lab.py 3                       # check Lab 3 in ~/claude-code-lab
    python check_lab.py all                     # check every lab
    python check_lab.py 6 --path C:\\labs\\cc    # your lab project is somewhere else

Each check looks at the files Claude Code created in your lab project and, when
something is missing, tells you what to do next. Nothing here needs an API key.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_PATH = Path.home() / "claude-code-lab"
BASELINE_TESTS = 5  # tests in the starting project
DOT_CLAUDE = ".claude"
BUGGY_MODULE = "contract_alerts.py"


class LabFailed(Exception):
    def __init__(self, msg: str, *fixes: str):
        super().__init__(msg)
        self.fixes = fixes


# ---------- helpers ----------

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def frontmatter(path: Path) -> dict[str, str]:
    """Return the simple `key: value` pairs between the opening --- markers."""
    text = read(path)
    if not text.startswith("---"):
        return {}
    block = text.split("---", 2)[1] if text.count("---") >= 2 else ""
    pairs = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith((" ", "-")):
            key, _, value = line.partition(":")
            pairs[key.strip()] = value.strip()
    if "paths" in pairs and not pairs["paths"]:
        pairs["paths"] = "list"  # paths given as a YAML list on the next lines
    return pairs


def run_pytest(lab: Path) -> tuple[int, int, str]:
    """Run the lab's tests and return (passed, failed, last line of output)."""
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                            cwd=lab, capture_output=True, text=True, timeout=120, check=False)
    if "No module named pytest" in result.stderr:
        raise LabFailed(f"pytest is not installed for this Python ({sys.executable}).",
                        f"Run: {Path(sys.executable).name} -m pip install -r requirements.txt   (in your lab project)",
                        "Then run this check again. Without pytest no test runs, so nothing can pass.")
    summary = (result.stdout.strip().splitlines() or ["no output"])[-1]
    words = summary.replace(",", " ").split()
    counts = {word: int(number) for number, word in zip(words, words[1:]) if number.isdigit()}
    passed = counts.get("passed", 0)
    failed = counts.get("failed", 0) + counts.get("error", 0) + counts.get("errors", 0)
    return passed, failed, summary


def git_lines(lab: Path, *args: str) -> list[str]:
    if shutil.which("git") is None:
        raise LabFailed("git is not installed.", "Install Git, then run setup_lab.py again.")
    result = subprocess.run(["git", *args], cwd=lab, capture_output=True, text=True, check=False)
    return [line for line in result.stdout.splitlines() if line.strip()]


def load_settings(lab: Path) -> dict:
    path = lab / DOT_CLAUDE / "settings.json"
    if not path.exists():
        raise LabFailed("No .claude/settings.json yet.", "Create it as shown in the lab (or ask Claude to create it).")
    try:
        return json.loads(read(path))
    except json.JSONDecodeError as e:
        raise LabFailed(f".claude/settings.json is not valid JSON: {e.msg} (line {e.lineno}).",
                        "Look for a missing comma or an extra comma before a closing } or ].") from e


def find_md(folder: Path, pattern: str = "*.md") -> list[Path]:
    return sorted(folder.glob(pattern)) if folder.exists() else []


# ---------- one function per lab ----------

def lab1(lab: Path) -> str:
    passed, failed, summary = run_pytest(lab)
    if failed:
        raise LabFailed(f"Tests still fail: {summary}",
                        "In Claude Code, ask: fix the bug in contract_alerts.py and run the tests.",
                        "Approve the edit when Claude asks (you started with --permission-mode manual).")
    if passed < BASELINE_TESTS:
        # pytest ran but found fewer tests than the starting project has: tests were
        # deleted, skipped or not collected, so a "pass" would prove nothing.
        raise LabFailed(f"Only {passed} of the {BASELINE_TESTS} starting tests ran and passed: {summary}",
                        "Run python -m pytest -q in the lab project and check that tests/ is still there.",
                        "Never delete or skip a failing test to make it pass: fix contract_alerts.py instead.")
    return f"all {passed} tests pass, the off-by-one bug is fixed"


def lab2(lab: Path) -> str:
    commits = git_lines(lab, "log", "--oneline")
    if len(commits) < 2:
        raise LabFailed("Only the starting commit exists.", "Finish Lab 2.1 step 4: ask Claude to commit with a descriptive message.")
    if BUGGY_MODULE in " ".join(git_lines(lab, "status", "--porcelain")):
        raise LabFailed("contract_alerts.py has changes that are not committed.", "Ask Claude: commit with a descriptive message.")
    return f"{len(commits)} commits, latest: {commits[0]}"


def lab3(lab: Path) -> str:
    text = read(lab / "CLAUDE.md")
    if not text:
        raise LabFailed("No CLAUDE.md in the project folder.", "Run /init inside Claude Code (Lab 3.1).")
    lines = len(text.splitlines())
    if lines > 200:
        raise LabFailed(f"CLAUDE.md has {lines} lines.", "Keep it under 200 lines: ask Claude to shorten it to what matters every session.")
    if "pytest" not in text:
        raise LabFailed("CLAUDE.md never mentions pytest.", "Add the test command, for example: - Run tests: python -m pytest -q")
    return f"CLAUDE.md found ({lines} lines) and it names the test command"


def lab4(lab: Path) -> str:
    agents = find_md(lab / DOT_CLAUDE / "agents")
    if not agents:
        raise LabFailed("No subagent in .claude/agents/.", "Lab 4.1: ask Claude to create a project-level code-reviewer subagent.")
    for agent in agents:
        meta = frontmatter(agent)
        missing = [k for k in ("name", "description") if not meta.get(k)]
        if missing:
            raise LabFailed(f"{agent.name} is missing {', '.join(missing)} in its frontmatter.",
                            "The file must start with --- then name: and description: lines, then ---.")
        if re.search(r"\b(Edit|Write)\b", meta.get("tools", "")):
            raise LabFailed(f"{agent.name} can edit files (tools includes Edit or Write).",
                            "A reviewer should be read-only: tools: Read, Grep, Glob, Bash")
    return f"{len(agents)} subagent(s): {', '.join(a.stem for a in agents)}"


def lab5(lab: Path) -> str:
    skill = lab / DOT_CLAUDE / "skills" / "contract-review" / "SKILL.md"
    if not frontmatter(skill).get("description"):
        raise LabFailed("No .claude/skills/contract-review/SKILL.md with a description.",
                        "Lab 5.1: create the folder and SKILL.md; the description says when to use it.")
    mcp = lab / ".mcp.json"
    if not mcp.exists():
        raise LabFailed("Skill OK, but no .mcp.json in the project.",
                        "Lab 5.2: claude mcp add --scope project contracts -- python <path>/contract_server.py")
    servers = json.loads(read(mcp)).get("mcpServers", {})
    if not servers:
        raise LabFailed(".mcp.json has no servers in mcpServers.", "Run the claude mcp add command from Lab 5.2 again.")
    return f"skill contract-review found; MCP servers: {', '.join(servers)}"


def hook_script(lab: Path) -> Path:
    scripts = [p for p in find_md(lab / DOT_CLAUDE / "hooks", "*") if p.suffix in (".py", ".sh")]
    if not scripts:
        raise LabFailed("No hook script (.py or .sh) in .claude/hooks/.", "Lab 6.1 step 1: save protect_tests.py there.")
    return scripts[0]


def run_hook(script: Path, file_path: str) -> int:
    payload = json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Edit",
                          "tool_input": {"file_path": file_path}})
    runner = [sys.executable] if script.suffix == ".py" else [shutil.which("bash") or "bash"]
    result = subprocess.run([*runner, str(script)], input=payload, capture_output=True, text=True, timeout=30, check=False)
    return result.returncode


def lab6(lab: Path) -> str:
    hooks = load_settings(lab).get("hooks", {}).get("PreToolUse", [])
    if not any("Edit" in entry.get("matcher", "") for entry in hooks):
        raise LabFailed("settings.json has no PreToolUse hook that matches Edit.",
                        'Add "matcher": "Edit|Write" under hooks.PreToolUse (Lab 6.1 step 2).')
    script = hook_script(lab)
    cases = {
        str(lab / "tests" / "test_contract_alerts.py"): 2,
        "C:\\labs\\cc\\tests\\test_contract_alerts.py": 2,
        str(lab / BUGGY_MODULE): 0,
    }
    for path, expected in cases.items():
        code = run_hook(script, path)
        if code != expected:
            verb = "block (exit 2)" if expected == 2 else "allow (exit 0)"
            raise LabFailed(f"{script.name} should {verb} an edit to {path}, but exited {code}.",
                            "Windows sends paths with backslashes: normalise them before you compare.")
    return f"{script.name} blocks test-file edits (also Windows paths) and allows other edits"


def lab7(lab: Path) -> str:
    skill = lab / DOT_CLAUDE / "skills" / "fix-bug" / "SKILL.md"
    meta = frontmatter(skill)
    if not meta:
        raise LabFailed("No .claude/skills/fix-bug/SKILL.md with frontmatter.", "Lab 7: create it exactly as shown.")
    if meta.get("disable-model-invocation", "").lower() not in ("true", "yes", "on", "1"):
        raise LabFailed("fix-bug can start on its own.", "Add disable-model-invocation: true so only you can run /fix-bug.")
    if "$ARGUMENTS" not in read(skill):
        raise LabFailed("fix-bug never uses $ARGUMENTS.", "Put $ARGUMENTS where the bug description should go.")
    return "/fix-bug is a manual-only command that takes arguments"


def lab8(lab: Path) -> str:
    rules = [r for r in find_md(lab / DOT_CLAUDE / "rules") if frontmatter(r).get("paths")]
    if not rules:
        raise LabFailed("No rule with paths: frontmatter in .claude/rules/.", "Lab 8.1: create .claude/rules/testing.md as shown.")
    deny = load_settings(lab).get("permissions", {}).get("deny", [])
    if not any("git push" in rule for rule in deny):
        raise LabFailed("No deny rule for git push in .claude/settings.json.", 'Lab 8.2: add "Bash(git push *)" (and "PowerShell(git push *)" on Windows) under permissions.deny.')
    return f"path-scoped rule {rules[0].name} and a git push deny rule"


def lab9(lab: Path) -> str:
    if not read(lab / "SPEC.md"):
        raise LabFailed("No SPEC.md.", "Project step 1: let Claude interview you, then write SPEC.md.")
    passed, failed, summary = run_pytest(lab)
    if failed:
        raise LabFailed(f"Tests fail: {summary}", "Ask Claude to keep going until every test passes, and show you the output.")
    if passed <= BASELINE_TESTS:
        raise LabFailed(f"Still {passed} tests, the same as the start.", "Project step 3: tests come first. Ask for failing tests before code.")
    return f"SPEC.md written; {passed} tests pass ({passed - BASELINE_TESTS} new)"


LABS = {"1": lab1, "2": lab2, "3": lab3, "4": lab4, "5": lab5, "6": lab6, "7": lab7, "8": lab8, "9": lab9}
TITLES = {"1": "First fix", "2": "Explore, plan, code, commit", "3": "CLAUDE.md", "4": "Subagent",
          "5": "Skill and MCP server", "6": "Hook", "7": "/fix-bug command", "8": "Rules and deny", "9": "Spec and TDD"}


def check(number: str, lab: Path) -> bool:
    try:
        detail = LABS[number](lab)
    except LabFailed as e:
        print(f"FAIL  Lab {number} {TITLES[number]}: {e}")
        for fix in e.fixes:
            print(f"      -> {fix}")
        return False
    print(f"PASS  Lab {number} {TITLES[number]}: {detail}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Check Module 7 lab work.")
    parser.add_argument("lab", choices=[*LABS, "all"], help="lab number, or all")
    parser.add_argument("--path", type=Path, default=DEFAULT_PATH, help=f"your lab project (default {DEFAULT_PATH})")
    args = parser.parse_args()
    lab = args.path.expanduser().resolve()
    if not (lab / BUGGY_MODULE).exists():
        sys.exit(f"No lab project at {lab}. Run: python setup_lab.py   (or pass --path)")
    numbers = list(LABS) if args.lab == "all" else [args.lab]
    results = [check(n, lab) for n in numbers]
    if len(numbers) > 1:
        print(f"\n{sum(results)}/{len(results)} labs pass")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
