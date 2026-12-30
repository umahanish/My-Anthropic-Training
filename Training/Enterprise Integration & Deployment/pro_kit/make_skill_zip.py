#!/usr/bin/env python3
"""Package a skill folder as a ZIP you can upload to claude.ai (Pro Lab P4).

    python make_skill_zip.py ../labs/data/skills/contract-review

It checks the three things that most often make an upload fail (SKILL.md is there, its `name`
matches the folder name, and it has a description), lists every file that goes into the ZIP so
you can review it first, and writes <name>.zip into pro_kit/dist/.

Standard library only: no pip install, no API key, no network.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME_RULE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")  # lowercase letters, digits and hyphens


def read_frontmatter(skill_md: Path) -> dict[str, str]:
    """Return the simple `key: value` lines between the first two `---` lines of SKILL.md."""
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields


def check_skill(folder: Path) -> tuple[list[str], list[str]]:
    """Return (problems that stop the upload, things a human reviewer should look at)."""
    problems: list[str] = []
    review: list[str] = []
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return [f"{folder.name} has no SKILL.md file."], review
    meta = read_frontmatter(skill_md)
    name = meta.get("name", "")
    if not name:
        problems.append("SKILL.md has no `name:` line in its frontmatter.")
    elif name != folder.name:
        problems.append(f"The folder is called '{folder.name}' but SKILL.md says name: {name}. Make them match.")
    elif not NAME_RULE.match(name):
        problems.append(f"The name '{name}' should use only lowercase letters, digits and hyphens.")
    if not meta.get("description"):
        problems.append("SKILL.md has no `description:` line. Claude uses it to decide when to run the skill.")
    tools = meta.get("allowed-tools", "")
    for tool, risk in (("Bash", "run any command"), ("Write", "create or change files")):
        if tool in tools:
            review.append(f"It asks for the {tool} tool, so it can {risk}.")
    scripts = [p for p in folder.rglob("*") if p.is_file() and p.suffix in {".py", ".sh", ".js", ".ps1"}]
    if scripts:
        review.append("It includes scripts. Read each one: " + ", ".join(str(p.relative_to(folder)) for p in scripts))
    text = " ".join(p.read_text(encoding="utf-8", errors="ignore") for p in folder.rglob("*") if p.is_file())
    if re.search(r"https?://", text):
        review.append("It mentions a web address. Check where data could go.")
    return problems, review


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage: python make_skill_zip.py <path to a skill folder>")
        return 2
    folder = Path(argv[0]).resolve()
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        return 2

    problems, review = check_skill(folder)
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    print(f"Skill folder: {folder.name}")
    print("Files that go into the ZIP:")
    for path in files:
        print(f"  {path.relative_to(folder)}")
    if problems:
        print("\nFix these before you upload:")
        for item in problems:
            print(f"  - {item}")
        return 1

    print("\nBefore you upload, a person should check:")
    for item in review or ["Nothing stood out. Still read SKILL.md once: does it do only what it says?"]:
        print(f"  - {item}")

    out_dir = HERE / "dist"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{folder.name}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, Path(folder.name) / path.relative_to(folder))
    print(f"\nWrote {out}")
    print("Upload it in claude.ai: Plugins in the sidebar > Add > Upload plugin.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
