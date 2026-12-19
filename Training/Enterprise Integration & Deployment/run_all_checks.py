#!/usr/bin/env python3
"""Trainer pre-flight for Module 9. Run it on the classroom image before a session.

    python run_all_checks.py

It checks that every reference solution passes the step checker, that every starter fails cleanly
(with a TODO, not a crash), that the example scripts run, that the data and SVG files parse, and that
every relative link in the Markdown files points at a file that exists, and that the Pro Lab P4
skill packager builds a ZIP.
Standard library only: no API key, no network.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import xml.dom.minidom
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABS = HERE / "labs"
LINK = re.compile(r"\]\(([^)\s]+)\)")
results: list[tuple[bool, str]] = []


def record(ok: bool, label: str, detail: str = "") -> None:
    results.append((ok, label))
    print(f"[{'PASS' if ok else 'FAIL'}] {label}" + (f"\n       {detail}" if detail and not ok else ""))


def run(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, timeout=120)


def check_solutions() -> None:
    proc = run(["check.py", "all", "--solution"], LABS)
    record(proc.returncode == 0, "every reference solution passes check.py", proc.stdout[-600:])


def check_starters() -> None:
    for lab in ("lab1", "lab2", "lab3", "lab4", "lab5"):
        proc = run(["check.py", lab, "--step", "1"], LABS)
        ok = proc.returncode == 1 and proc.stdout.startswith(f"[TODO] {lab} step 1")
        record(ok, f"{lab} starter fails cleanly at step 1", (proc.stdout + proc.stderr)[-400:])


def check_scripts() -> None:
    scripts = [
        (["solutions/lab1_model_choice.py"], LABS, "Your policy: $345.62/month"),
        (["solutions/lab2_governance.py"], LABS, "omar"),
        (["solutions/lab3_enterprise_search.py"], LABS, "hrwiki-02"),
        (["solutions/lab4_skill_review.py"], LABS, "doc-logger: Fail"),
        (["solutions/lab4_skill_review.py", "challenge"], LABS, "shell-profile-helper: Fail"),
        (["solutions/lab5_managed_settings.py"], LABS, "deny   Read(./secrets/prod.key)"),
        (["capstone/print_matrix.py"], HERE, "fin-quant-01"),
        (["pro_kit/make_skill_zip.py", "labs/data/skills/contract-review"], HERE, "contract-review.zip"),
    ]
    for args, cwd, expected in scripts:
        proc = run(args, cwd)
        ok = proc.returncode == 0 and expected in proc.stdout
        record(ok, f"{' '.join(args)} runs and prints '{expected}'", (proc.stdout + proc.stderr)[-400:])


def check_skill_zip() -> None:
    """The ZIP for Pro Lab P4 must hold the skill folder with SKILL.md inside it."""
    import zipfile
    out = HERE / "pro_kit" / "dist" / "contract-review.zip"
    try:
        names = zipfile.ZipFile(out).namelist()
        record("contract-review/SKILL.md" in names, "Pro Lab P4 ZIP holds contract-review/SKILL.md", str(names))
    except (OSError, zipfile.BadZipFile) as exc:
        record(False, "Pro Lab P4 ZIP holds contract-review/SKILL.md", str(exc))


def check_files() -> None:
    for path in sorted(HERE.rglob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
            record(True, f"JSON parses: {path.relative_to(HERE)}")
        except json.JSONDecodeError as exc:
            record(False, f"JSON parses: {path.relative_to(HERE)}", str(exc))
    for path in sorted((HERE / "images").glob("*.svg")):
        try:
            xml.dom.minidom.parse(str(path))
            record(True, f"SVG parses: {path.relative_to(HERE)}")
        except Exception as exc:  # any XML error
            record(False, f"SVG parses: {path.relative_to(HERE)}", str(exc))


def check_links() -> None:
    for page in sorted(HERE.rglob("*.md")):
        broken = []
        for target in LINK.findall(page.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            file_part = target.split("#", 1)[0]
            if file_part and not (page.parent / file_part).exists():
                broken.append(target)
        record(not broken, f"links resolve: {page.relative_to(HERE)}", f"broken: {broken}")


def main() -> int:
    check_solutions()
    check_starters()
    check_scripts()
    check_skill_zip()
    check_files()
    check_links()
    failed = [label for ok, label in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
