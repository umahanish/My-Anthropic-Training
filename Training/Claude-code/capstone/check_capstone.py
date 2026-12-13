"""Check a repository's Claude Code setup against the capstone rubric's must-haves.

    python check_capstone.py /path/to/your/repo

It only reads files. It checks the parts a script can check (files exist, the
shape is right). Your demo and CAPSTONE.md cover the rest.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from check_lab import frontmatter, read  # noqa: E402  (shared helpers)

MAX_CLAUDE_MD_LINES = 200
DOT_CLAUDE = ".claude"


def check_claude_md(repo: Path) -> str:
    path = repo / "CLAUDE.md"
    if not path.exists():
        return "FAIL: no CLAUDE.md. Run /init, then edit it"
    lines = len(read(path).splitlines())
    if lines > MAX_CLAUDE_MD_LINES:
        return f"FAIL: CLAUDE.md has {lines} lines; keep it under {MAX_CLAUDE_MD_LINES} (move detail to rules or skills)"
    return f"PASS: CLAUDE.md, {lines} lines"


def check_skills(repo: Path) -> str:
    skills = sorted((repo / DOT_CLAUDE / "skills").glob("*/SKILL.md"))
    described = [s.parent.name for s in skills if frontmatter(s).get("description")]
    if not described:
        return "FAIL: no skill with a description in .claude/skills/<name>/SKILL.md"
    return f"PASS: skills: {', '.join(described)}"


def check_agents(repo: Path) -> str:
    agents = sorted((repo / DOT_CLAUDE / "agents").glob("*.md"))
    valid = [a.stem for a in agents if frontmatter(a).get("name") and frontmatter(a).get("description")]
    if not valid:
        return "FAIL: no subagent with name and description in .claude/agents/"
    return f"PASS: subagents: {', '.join(valid)}"


def load_settings(repo: Path) -> dict:
    text = read(repo / DOT_CLAUDE / "settings.json")
    try:
        return json.loads(text) if text else {}
    except json.JSONDecodeError as error:
        print(f"FAIL: .claude/settings.json is not valid JSON ({error})")
        return {}


def check_enforced(settings: dict) -> str:
    hooks = settings.get("hooks", {})
    deny = settings.get("permissions", {}).get("deny", [])
    if not hooks:
        return "FAIL: no hooks in .claude/settings.json (one enforced check is required)"
    if not deny:
        return "FAIL: no permissions.deny rules in .claude/settings.json"
    return f"PASS: hook events: {', '.join(hooks)}; deny rules: {len(deny)}"


def check_proof(repo: Path) -> str:
    proof = repo / "CAPSTONE.md"
    if not proof.exists():
        return "FAIL: no CAPSTONE.md (what you set up, why, and the test that proves your hook works)"
    return "PASS: CAPSTONE.md"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", type=Path, help="the repository you set up")
    repo = parser.parse_args().repo.expanduser().resolve()
    if not repo.is_dir():
        print(f"No folder at {repo}")
        return 1
    results = [
        check_claude_md(repo),
        check_skills(repo),
        check_agents(repo),
        check_enforced(load_settings(repo)),
        check_proof(repo),
    ]
    for line in results:
        print(line)
    passed = sum(line.startswith("PASS") for line in results)
    print(f"\n{passed}/{len(results)} must-haves in place")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
