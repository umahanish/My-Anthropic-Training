#!/usr/bin/env python3
"""Offline checks for the consulting skills library. No API key, no network.

    python run_all_checks.py

Checks that every skill's front matter passes package_skills.py, that every SKILL.md has the same
sections, that the README lists all 21 skills with working links, that the Lab D "fix me" skill
still fails in the ways the lab expects, that each ZIP has the skill folder at its root, and that
every relative link in this folder resolves.
"""
from __future__ import annotations

import re
import sys
import tempfile
import urllib.parse
import zipfile
from pathlib import Path

from package_skills import SKILLS, all_skill_folders, build_zip, check_skill

HERE = Path(__file__).resolve().parent
README = HERE / "README.md"
FIX_ME = HERE / "lab" / "fix-me" / "Client-Interview-Notes"
EXPECTED_COUNT = 21
SECTIONS = ["## When to use", "## Inputs to gather", "## Ground rules", "## Method",
            "## Quality checks", "## Output template"]
ROW = re.compile(r"^\| (\d{2}) \| \[`([a-z0-9-]+)`\]\(skills/([a-z0-9-]+)/SKILL\.md\)", re.M)
LINK = re.compile(r"\]\(([^)\s]+)\)")

results: list[tuple[bool, str]] = []


def record(ok: bool, name: str, detail: str = "") -> None:
    results.append((ok, name))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))


def check_front_matter() -> None:
    folders = all_skill_folders()
    record(len(folders) == EXPECTED_COUNT, f"skills/ holds {EXPECTED_COUNT} skills", f"found {len(folders)}")
    for folder in folders:
        problems = check_skill(folder)
        record(not problems, f"Front matter: {folder.name}", "; ".join(problems))


def check_sections() -> None:
    for folder in all_skill_folders():
        body = (folder / "SKILL.md").read_text(encoding="utf-8")
        missing = [s for s in SECTIONS if s not in body]
        if "```markdown" not in body:
            missing.append("a ```markdown output template block")
        record(not missing, f"Sections: {folder.name}", f"missing {missing}")


def check_readme_table() -> None:
    rows = ROW.findall(README.read_text(encoding="utf-8"))
    numbers = [number for number, _, _ in rows]
    record(numbers == [f"{n:02d}" for n in range(1, EXPECTED_COUNT + 1)],
           "README table numbers the skills 01 to 21", f"found {numbers}")
    mismatched = [name for _, name, target in rows if name != target]
    record(not mismatched, "README link text matches each skill folder", f"{mismatched}")
    listed = {name for _, name, _ in rows}
    on_disk = {folder.name for folder in all_skill_folders()}
    record(listed == on_disk, "README lists exactly the skills on disk",
           f"not listed {sorted(on_disk - listed)}, missing {sorted(listed - on_disk)}")


def check_fix_me() -> None:
    """Lab D asks students to fix this skill, so it must keep failing for the documented reasons."""
    problems = " ".join(check_skill(FIX_ME))
    expected = ["lowercase letters", "must match", "third person", "XML tags"]
    lacking = [word for word in expected if word not in problems]
    record(not lacking, "Lab D fix-me skill fails for the four documented reasons", f"no {lacking}")


def check_zips() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        for folder in all_skill_folders():
            names = zipfile.ZipFile(build_zip(folder, Path(tmp))).namelist()
            roots = {name.split("/", 1)[0] for name in names}
            ok = roots == {folder.name} and f"{folder.name}/SKILL.md" in names
            record(ok, f"ZIP layout: {folder.name}", f"{names}")


def check_links() -> None:
    for page in sorted(HERE.rglob("*.md")):
        broken = []
        for target in LINK.findall(page.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = urllib.parse.unquote(target.split("#", 1)[0])
            if path and not (page.parent / path).exists():
                broken.append(target)
        record(not broken, f"Links resolve: {page.relative_to(HERE).as_posix()}", f"broken {broken}")


def main() -> int:
    if not SKILLS.is_dir():
        print(f"No skills folder at {SKILLS}")
        return 1
    check_front_matter()
    check_sections()
    check_readme_table()
    check_fix_me()
    check_zips()
    check_links()
    failed = [name for ok, name in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
