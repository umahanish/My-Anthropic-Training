"""Checker for Lab 7.4b: the Sonnet lead, Opus reviewer and Haiku team.

    python check_agents.py --path ~/routing-lab               # whole lab
    python check_agents.py --path ~/routing-lab --agents-only # after Step 2

It reads your .claude/agents/*.md files and contract_alerts.py. It runs
nothing and needs no API key. Each FAIL line says what to change.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

VALID_MODELS = {"haiku", "sonnet", "opus", "fable", "inherit"}
WRITE_TOOLS = {"Edit", "Write", "NotebookEdit"}

# name -> (model, must have these tools, must not have these tools, extra fields)
EXPECTED = {
    "repo-mapper": ("haiku", set(), WRITE_TOOLS | {"Bash"}, {}),
    "call-site-finder": ("haiku", set(), WRITE_TOOLS | {"Bash"}, {}),
    "test-auditor": ("haiku", {"Bash"}, WRITE_TOOLS, {"isolation": "worktree"}),
    "plan-reviewer": ("opus", set(), WRITE_TOOLS | {"Bash"}, {}),
}


def front_matter(text: str) -> dict[str, str]:
    """Return the simple key: value pairs between the first two --- lines."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip("\"'")
    return {}  # no closing --- line


def tool_set(value: str) -> set[str]:
    value = value.strip().strip("[]")
    return {t.strip().strip("\"'") for t in value.split(",") if t.strip()}


def check_agent(agents_dir: Path, name: str) -> list[tuple[bool, str]]:
    model, need, forbid, extra = EXPECTED[name]
    path = agents_dir / f"{name}.md"
    if not path.is_file():
        return [(False, f"{name}: missing. Create .claude/agents/{name}.md (LAB.md Step 2).")]
    fields = front_matter(path.read_text(encoding="utf-8"))
    if not fields:
        return [(False, f"{name}: no front matter. The file must start with --- and the fields, then ---.")]
    out: list[tuple[bool, str]] = []
    out.append((fields.get("name") == name, f"{name}: name field is '{name}'"))
    out.append((len(fields.get("description", "")) >= 20,
                f"{name}: description says when to use it (at least a sentence)"))
    got = fields.get("model", "")
    if got not in VALID_MODELS:
        out.append((False, f"{name}: model '{got}' should be one of {', '.join(sorted(VALID_MODELS))}"))
    else:
        out.append((got == model, f"{name}: model is {model} (found {got})"))
    if "tools" not in fields:
        out.append((False, f"{name}: no tools line, so it gets every tool. List only the tools it needs."))
    else:
        tools = tool_set(fields["tools"])
        missing = need - tools
        extra_tools = tools & forbid
        out.append((not missing, f"{name}: has the tools it needs" + (f" (add {', '.join(sorted(missing))})" if missing else "")))
        out.append((not extra_tools, f"{name}: can't edit or change files" + (f" (remove {', '.join(sorted(extra_tools))})" if extra_tools else "")))
    for key, value in extra.items():
        out.append((fields.get(key) == value, f"{name}: {key}: {value}"))
    if name == "plan-reviewer":
        desc = fields.get("description", "").lower()
        out.append(("plan" in desc and ("done" in desc or "finish" in desc),
                    "plan-reviewer: description says to use it before a plan and before done"))
    return out


def check_fix(project: Path) -> list[tuple[bool, str]]:
    source = project / "contract_alerts.py"
    if not source.is_file():
        return [(False, "contract_alerts.py not found. Is --path your lab project?")]
    text = source.read_text(encoding="utf-8")
    fixed = ".days - 1" not in text and "(end_date - today).days" in text
    return [(fixed, "the days_until bug is fixed in contract_alerts.py")]


def check(project: Path, agents_only: bool = False) -> list[tuple[bool, str]]:
    if not project.is_dir():
        return [(False, f"{project} is not a folder. Run setup_lab.py --dest first (LAB.md Step 1).")]
    agents_dir = project / ".claude" / "agents"
    results: list[tuple[bool, str]] = []
    for name in EXPECTED:
        results.extend(check_agent(agents_dir, name))
    if not agents_only:
        results.extend(check_fix(project))
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check Lab 7.4b.")
    parser.add_argument("--path", default=str(Path.home() / "routing-lab"),
                        help="your lab project (default: ~/routing-lab)")
    parser.add_argument("--agents-only", action="store_true", help="check only the subagent files")
    args = parser.parse_args(argv)
    results = check(Path(args.path).expanduser(), args.agents_only)
    for ok, message in results:
        print(f"{'PASS' if ok else 'FAIL'}  {message}")
    passed = all(ok for ok, _ in results)
    print(f"RESULT: {'PASS' if passed else 'FAIL'} ({sum(ok for ok, _ in results)}/{len(results)})")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
