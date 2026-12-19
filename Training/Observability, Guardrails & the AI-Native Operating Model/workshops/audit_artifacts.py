"""Audit CLAUDE.md files, skills and subagents for signs of drift (Topic 10.4).

Usage (from the workshops folder):

    python audit_artifacts.py                          # audits sample_artifacts/
    python audit_artifacts.py path/to/your/project     # audits your own project
    python audit_artifacts.py --today 2026-12-19       # fixed date, for repeatable output

It reads files only. It never changes them, never calls a model and needs no API key.
Standard library only, Python 3.10 or newer.

What it looks for, and why:

    OWNER       Nobody is named as owner, so nobody will notice when it goes wrong.
    STALE       No review date, or the last review is older than --max-age-days.
    WORKAROUND  Text that works around an old model's weakness ("the model forgets",
                "repeat", an old model name, shouting in capitals). New models may
                not need it, and it can make them over-react.
    NO_REASON   A rule (Never..., Always..., Do not...) with no reason. If nobody can
                say why it exists, it is a deletion candidate.
    DEAD_REF    It names a file that is not there any more.
    LENGTH      A CLAUDE.md over 200 lines. It loads into every session and costs
                tokens every time.
    SKILL_DESC  A skill with no description, or one that doesn't say when to use it.
    AGENT_TOOLS A subagent with no tools list, so it gets every tool (least privilege).
    AGENT_DESC  A subagent description too short for Claude to know when to use it.
    NO_EVAL     Nothing records which eval protects it, so a silent regression would
                go unnoticed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass
from pathlib import Path

MAX_CLAUDE_MD_LINES = 200

WORKAROUND_PATTERNS = [
    (r"\bmodel (forgets|is bad at|gets confused|ignores)\b", "describes a model weakness"),
    (r"\b(repeat|re-?read)\b.*\b(question|instructions?|file)\b", "asks for repetition"),
    (r"\btwice\b", "asks for things twice"),
    (r"\bclaude[- ]?(instant|1|2|3)(\.\d)?\b", "names an old model"),
    (r"\b(sonnet|opus|haiku) 3(\.\d)?\b", "names an old model"),
    (r"\bdo not hallucinate\b", "a vague instruction that changes nothing"),
    (r"!{2,}", "shouts with exclamation marks"),
]
SHOUT_WORDS = re.compile(r"\b(ALWAYS|NEVER|IMPORTANT|MUST|CRITICAL)\b")
RULE_START = re.compile(r"^\s*(?:[-*]|\d+\.)?\s*(never|always|do not|don't|must|only)\b", re.I)
REASON_WORDS = re.compile(r"\b(because|so that|so a|so the|since|otherwise|to keep|to avoid)\b", re.I)
BACKTICK_PATH = re.compile(r"`([^`\s]+\.(?:py|md|sh|csv|json|jsonl|txt|yaml|yml|toml))`")
META_COMMENT = re.compile(r"<!--\s*([a-z_]+)\s*:\s*(.*?)\s*-->", re.I)


@dataclass
class Finding:
    code: str
    line: int
    message: str


def parse_frontmatter(text: str) -> tuple[dict[str, str], int]:
    """Return (fields, number of lines the frontmatter takes)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, 0
    fields: dict[str, str] = {}
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return fields, i + 1
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return {}, 0


def metadata(text: str) -> dict[str, str]:
    """Owner, review date and eval can sit in frontmatter or in <!-- key: value --> comments."""
    fields, _ = parse_frontmatter(text)
    for key, value in META_COMMENT.findall(text):
        fields.setdefault(key.lower(), value)
    return fields


def project_root(path: Path) -> Path:
    """The folder that holds .claude/ (or the CLAUDE.md itself)."""
    for parent in path.parents:
        if parent.name == ".claude":
            return parent.parent
    return path.parent


def kind_of(path: Path) -> str:
    if path.name == "CLAUDE.md":
        return "CLAUDE.md"
    if path.name == "SKILL.md":
        return "skill"
    return "subagent"


def find_artifacts(root: Path) -> list[Path]:
    found = set(root.rglob("CLAUDE.md"))
    found.update(root.rglob(".claude/skills/*/SKILL.md"))
    found.update(p for p in root.rglob(".claude/agents/*.md"))
    return sorted(p for p in found if ".git" not in p.parts)


def audit_file(path: Path, today: dt.date, max_age_days: int) -> list[Finding]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    meta = metadata(text)
    kind = kind_of(path)
    findings: list[Finding] = []

    if not meta.get("owner"):
        findings.append(Finding("OWNER", 1, "No owner. Add 'owner: <team or person>' so someone is responsible."))

    reviewed = meta.get("last_reviewed", "")
    try:
        age = (today - dt.date.fromisoformat(reviewed)).days
        if age > max_age_days:
            findings.append(Finding("STALE", 1, f"Last reviewed {reviewed}, {age} days ago. Review it, then update the date."))
    except ValueError:
        findings.append(Finding("STALE", 1, "No 'last_reviewed: YYYY-MM-DD'. Nobody can tell when it was last checked."))

    if not meta.get("eval"):
        findings.append(Finding("NO_EVAL", 1, "No 'eval:' line naming the eval case that protects it. Its correctness rests on 'it worked once'."))

    _, body_start = parse_frontmatter(text)
    root = project_root(path)
    for number, line in enumerate(lines, start=1):
        if number <= body_start or META_COMMENT.search(line):
            continue
        for pattern, why in WORKAROUND_PATTERNS:
            if re.search(pattern, line, re.I):
                findings.append(Finding("WORKAROUND", number, f"Looks like a workaround ({why}): {line.strip()[:70]}"))
                break
        else:
            if len(SHOUT_WORDS.findall(line)) >= 1 and line.strip().upper() != line.strip():
                findings.append(Finding("WORKAROUND", number, f"Shouting in capitals. Current models follow plain wording: {line.strip()[:70]}"))
        if RULE_START.match(line) and not REASON_WORDS.search(line):
            findings.append(Finding("NO_REASON", number, f"Rule with no reason. Add 'because ...' or delete it: {line.strip()[:70]}"))
        for ref in BACKTICK_PATH.findall(line):
            if not (root / ref).exists():
                findings.append(Finding("DEAD_REF", number, f"Names {ref}, which does not exist."))

    if kind == "CLAUDE.md" and len(lines) > MAX_CLAUDE_MD_LINES:
        findings.append(Finding("LENGTH", len(lines), f"{len(lines)} lines. Aim for under {MAX_CLAUDE_MD_LINES}; move workflow detail into skills."))

    fields, _ = parse_frontmatter(text)
    if kind == "skill":
        description = fields.get("description", "")
        if not description:
            findings.append(Finding("SKILL_DESC", 1, "No description. Claude uses it to decide when to load the skill."))
        elif not re.search(r"\b(use when|use it when|when the user|when you)\b", description, re.I):
            findings.append(Finding("SKILL_DESC", 1, "The description doesn't say when to use the skill. Add 'Use when ...'."))
    if kind == "subagent":
        if not fields.get("tools"):
            findings.append(Finding("AGENT_TOOLS", 1, "No 'tools:' list, so it inherits every tool. List only the tools it needs."))
        if len(fields.get("description", "")) < 40:
            findings.append(Finding("AGENT_DESC", 1, "Description too short for Claude to know when to delegate. Say what it does and when."))

    return sorted(findings, key=lambda f: f.line)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", nargs="?", default=str(Path(__file__).parent / "sample_artifacts"))
    parser.add_argument("--today", default=dt.date.today().isoformat(), help="date to measure review age from")
    parser.add_argument("--max-age-days", type=int, default=90)
    parser.add_argument("--strict", action="store_true", help="exit 1 if anything is found (for CI)")
    args = parser.parse_args(argv)

    root = Path(args.path)
    today = dt.date.fromisoformat(args.today)
    artifacts = find_artifacts(root)
    if not artifacts:
        print(f"No CLAUDE.md, skills or subagents found under {root}")
        return 0

    total = 0
    counts: dict[str, int] = {}
    for path in artifacts:
        findings = audit_file(path, today, args.max_age_days)
        total += len(findings)
        label = f"{kind_of(path)}: {path.relative_to(root)}"
        print(f"\n{label}  ({len(findings)} finding{'s' if len(findings) != 1 else ''})")
        for f in findings:
            counts[f.code] = counts.get(f.code, 0) + 1
            print(f"  line {f.line:<3} {f.code:<11} {f.message}")
        if not findings:
            print("  clean")

    summary = ", ".join(f"{code} {n}" for code, n in sorted(counts.items()))
    files = f"{len(artifacts)} file" + ("s" if len(artifacts) != 1 else "")
    print(f"\n{total} finding{'s' if total != 1 else ''} in {files}" + (f" ({summary})" if summary else ""))
    return 1 if args.strict and total else 0


if __name__ == "__main__":
    sys.exit(main())
