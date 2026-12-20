"""Trainer pre-flight for Lesson 7.4b (model routing with subagents).

    python run_all_checks.py

Builds throwaway lab projects from ../lab-repo, proves the reference subagents
in agents/ pass check_agents.py, proves common mistakes fail, and checks the
lesson's links, diagram and fact-check notes. No API key, no network, nothing
left behind.
"""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB_REPO = HERE.parent / "lab-repo"
AGENTS = HERE / "agents"
DOCS = ["README.md", "LAB.md", "TRAINER_NOTES.md"]
LINK = re.compile(r"\]\(([^)\s]+)\)")

sys.path.insert(0, str(HERE))
import check_agents  # noqa: E402  (local module, path set above)

results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{': ' + detail if detail else ''}")


def failures(project: Path, agents_only: bool = False) -> list[str]:
    return [msg for ok, msg in check_agents.check(project, agents_only) if not ok]


def make_project(root: Path, name: str, fixed: bool, with_agents: bool) -> Path:
    project = root / name
    shutil.copytree(LAB_REPO, project, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    if fixed:
        alerts = project / "contract_alerts.py"
        alerts.write_text(alerts.read_text(encoding="utf-8").replace(".days - 1", ".days"), encoding="utf-8")
    if with_agents:
        shutil.copytree(AGENTS, project / ".claude" / "agents")
    return project


def edit_agent(project: Path, name: str, old: str, new: str) -> None:
    path = project / ".claude" / "agents" / f"{name}.md"
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise ValueError(f"{old!r} not in {name}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def check_reference(root: Path) -> None:
    done = make_project(root, "done", fixed=True, with_agents=True)
    bad = failures(done)
    record("reference subagents and fix pass the checker", not bad, "; ".join(bad))

    fresh = make_project(root, "fresh", fixed=False, with_agents=False)
    record("a fresh project fails (no agents, bug not fixed)",
           len(failures(fresh)) == 5 and any("bug" in m for m in failures(fresh)))
    record("--agents-only ignores the bug once agents exist",
           not failures(make_project(root, "agents", fixed=False, with_agents=True), agents_only=True))


MISTAKES = [
    ("reviewer that can edit", "plan-reviewer", "tools: Read, Grep, Glob", "tools: Read, Grep, Glob, Edit"),
    ("reviewer on haiku", "plan-reviewer", "model: opus", "model: haiku"),
    ("auditor without worktree", "test-auditor", "isolation: worktree\n", ""),
    ("auditor without Bash", "test-auditor", "tools: Read, Grep, Glob, Bash", "tools: Read, Grep, Glob"),
    ("mapper with no tools line", "repo-mapper", "tools: Read, Grep, Glob\n", ""),
    ("mapper on a model that doesn't exist", "repo-mapper", "model: haiku", "model: haiku-fast"),
    ("finder with a wrong name", "call-site-finder", "name: call-site-finder", "name: finder"),
]


def check_mistakes(root: Path) -> None:
    for i, (label, agent, old, new) in enumerate(MISTAKES):
        project = make_project(root, f"mistake{i}", fixed=True, with_agents=True)
        edit_agent(project, agent, old, new)
        bad = failures(project)
        record(f"checker catches: {label}", bool(bad) and all(agent in m for m in bad), "; ".join(bad))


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

    svg = HERE / "images" / "model-routing.svg"
    try:
        ET.parse(svg)
        record("diagram is valid SVG", True)
    except (ET.ParseError, OSError) as err:
        record("diagram is valid SVG", False, str(err))

    readme = (HERE / "README.md").read_text(encoding="utf-8")
    lab = (HERE / "LAB.md").read_text(encoding="utf-8")
    record("README fact-checks the advisor (retires 5 January 2027) and JEV",
           "5 January 2027" in readme and "Jev" in readme and "```mermaid" in readme)
    record("the student lab doesn't depend on the retiring --advisor flag", "--advisor" not in lab)
    names = set(check_agents.EXPECTED)
    record("lab and checker use the same four subagents",
           all(n in lab for n in names) and {p.stem for p in AGENTS.glob("*.md")} == names)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        check_reference(root)
        check_mistakes(root)
    check_docs()
    passed = sum(ok for _, ok, _ in results)
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
