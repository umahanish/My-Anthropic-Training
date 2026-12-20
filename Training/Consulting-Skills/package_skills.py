#!/usr/bin/env python3
"""Check and package the consulting skills so you can upload them to claude.ai.

    python package_skills.py --check                 # check every skill, write nothing
    python package_skills.py skills/problem-framing  # check one skill and build dist/problem-framing.zip
    python package_skills.py --all                   # check every skill and build one ZIP per skill

What it checks in each SKILL.md (the rules in Anthropic's skill docs and the Agent Skills spec):
  - the file starts with YAML front matter between two `---` lines
  - `name` is there, has 64 characters or fewer, uses only lowercase letters, digits and single
    hyphens, matches the folder name, and doesn't contain the reserved words "anthropic" or "claude"
  - `description` is there, has 1,024 characters or fewer, has no XML tags, and is written in the
    third person ("Builds ...", not "I build ..." or "You can ...")
  - the instructions after the front matter are under 500 lines

Each ZIP has the skill folder at its root (problem-framing/SKILL.md), which is what claude.ai expects.
Standard library only: no pip install, no API key, no network.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE / "skills"
DIST = HERE / "dist"

NAME_RULE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NAME_MAX = 64            # Agent Skills spec and claude.ai upload limit
DESCRIPTION_MAX = 1024   # same sources
BODY_MAX_LINES = 500     # Anthropic's best-practice limit for the SKILL.md body
RESERVED_WORDS = ("anthropic", "claude")
XML_TAG = re.compile(r"<[^>]*>")
WHEN_TO_USE = re.compile(r"\buse (when|at|for|before|after)\b", re.IGNORECASE)
FIRST_OR_SECOND_PERSON = re.compile(r"^(i|i'm|i'll|we|you|your|this skill lets you)\b", re.IGNORECASE)


def split_skill_file(text: str) -> tuple[dict[str, str], list[str], list[str]]:
    """Return (front matter fields, body lines, problems) for the text of a SKILL.md file."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, lines, ["SKILL.md must start with a line that is just `---` (YAML front matter)."]
    try:
        end = next(i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration:
        return {}, lines, ["The front matter has no closing `---` line."]
    fields: dict[str, str] = {}
    problems: list[str] = []
    for line in lines[1:end]:
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue  # blank lines, comments and nested values (for example under metadata:)
        key, sep, value = line.partition(":")
        if not sep:
            problems.append(f"Front matter line is not `key: value`: {line.strip()}")
        elif key.strip() in fields:
            problems.append(f"`{key.strip()}` appears twice in the front matter.")
        else:
            fields[key.strip()] = value.strip().strip("\"'")
    return fields, lines[end + 1:], problems


def name_problems(name: str, folder_name: str) -> list[str]:
    if not name:
        return ["The front matter has no `name:`."]
    problems = []
    if len(name) > NAME_MAX:
        problems.append(f"`name` has {len(name)} characters; the limit is {NAME_MAX}.")
    if not NAME_RULE.match(name):
        problems.append(f"`name: {name}` may use only lowercase letters, digits and single hyphens.")
    if name != folder_name:
        problems.append(f"The folder is '{folder_name}' but `name` is '{name}'. They must match.")
    problems += [f"`name` contains the reserved word '{word}'." for word in RESERVED_WORDS if word in name]
    return problems


def description_problems(description: str) -> list[str]:
    if not description:
        return ["The front matter has no `description:`. Claude uses it to decide when to use the skill."]
    if description in {">", "|", ">-", "|-"}:
        return ["Write `description` on one line, so every tool reads it the same way."]
    problems = []
    if len(description) > DESCRIPTION_MAX:
        problems.append(f"`description` has {len(description)} characters; the limit is {DESCRIPTION_MAX}.")
    if XML_TAG.search(description):
        problems.append("`description` must not contain XML tags such as <example>.")
    if FIRST_OR_SECOND_PERSON.match(description):
        problems.append("Write `description` in the third person, for example 'Builds ...', not 'I ...' or 'You ...'.")
    if not WHEN_TO_USE.search(description):
        problems.append("Say when to use the skill in `description`, for example '... Use when the user asks ...'.")
    return problems


def check_skill(folder: Path) -> list[str]:
    """Return every problem that would stop the skill uploading or triggering well. Empty means OK."""
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return [f"{folder.name} has no SKILL.md file (the name must be in capitals)."]
    fields, body, problems = split_skill_file(skill_md.read_text(encoding="utf-8"))
    if not fields:
        return problems
    problems += name_problems(fields.get("name", ""), folder.name)
    problems += description_problems(fields.get("description", ""))
    if len(body) >= BODY_MAX_LINES:
        problems.append(f"The instructions are {len(body)} lines; keep them under {BODY_MAX_LINES}.")
    return problems


def build_zip(folder: Path, out_dir: Path = DIST) -> Path:
    """Write <name>.zip with the skill folder at its root and return its path."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{folder.name}.zip"
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, (Path(folder.name) / path.relative_to(folder)).as_posix())
    return out


def all_skill_folders() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


def report(folder: Path) -> bool:
    problems = check_skill(folder)
    print(f"{'OK  ' if not problems else 'FIX '} {folder.name}")
    for problem in problems:
        print(f"      - {problem}")
    return not problems


def main(argv: list[str]) -> int:
    if argv == ["--check"] or argv == ["--all"]:
        folders = all_skill_folders()
    elif len(argv) == 1 and not argv[0].startswith("-"):
        folders = [Path(argv[0]).resolve()]
        if not folders[0].is_dir():
            print(f"Not a folder: {folders[0]}")
            return 2
    else:
        print(__doc__)
        return 2

    results = [report(folder) for folder in folders]
    if not all(results):
        print("\nFix the problems above, then run this again.")
        return 1
    if argv == ["--check"]:
        print(f"\nAll {len(folders)} skills passed.")
        return 0
    for folder in folders:
        print(f"Wrote {build_zip(folder).relative_to(HERE)}")
    print("\nUpload each ZIP in claude.ai: Plugins in the sidebar > Add > Upload plugin.")
    print("If your sidebar shows Customize instead: Customize > Skills > + > Create skill > Upload a skill.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
