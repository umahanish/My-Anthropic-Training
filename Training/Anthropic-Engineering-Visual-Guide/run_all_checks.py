"""Offline checks for the Anthropic Engineering visual guide. No network, no API key.

    python run_all_checks.py           # structure, sources and links
    python run_all_checks.py --render  # also draws every Mermaid diagram with mmdc, if it is installed

Checks that all 22 articles are in the README table with an anthropic.com link, that every card has the
same sections, a Mermaid diagram, a source link that matches the table and two check questions, that
the one-page gallery lists all 22 with the same links and its poster is current, and that every relative
link in this folder resolves.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
README = HERE / "README.md"
CARDS = HERE / "cards"
GALLERY = HERE / "gallery.md"
POSTER = HERE / "gallery" / "engineering-gallery.svg"

SOURCE = re.compile(r"https://www\.anthropic\.com/(?:research|institute)/[A-Za-z0-9-]+")
ROW = re.compile(r"^\| (\d{2}) \| \[[^\]]+\]\((https://www\.anthropic\.com/(?:research|institute)/[A-Za-z0-9-]+)\)", re.M)
ARTICLES = 22
LINK = re.compile(r"\]\(([^)\s]+)\)")
MERMAID = re.compile(r"```mermaid\n(.*?)```", re.S)
DIAGRAM_TYPES = ("flowchart", "graph", "sequenceDiagram", "stateDiagram", "classDiagram", "mindmap", "timeline")
SECTIONS = ["## The picture", "## How it works", "## The architect's takeaway",
            "## Teach it in 10 minutes", "## Check yourself"]

results: list[tuple[bool, str]] = []


def record(ok: bool, name: str, detail: str = "") -> None:
    results.append((ok, name))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def check_table() -> dict[str, str]:
    rows = dict(ROW.findall(README.read_text(encoding="utf-8")))
    expected = {f"{n:02d}" for n in range(1, ARTICLES + 1)}
    missing = sorted(expected - rows.keys())
    record(not missing, f"README table lists articles 01 to {ARTICLES}", f"missing {missing}" if missing else "")
    record(len(set(rows.values())) == len(rows), "Each article has its own source link")
    return rows


def check_cards(rows: dict[str, str]) -> None:
    text = README.read_text(encoding="utf-8")
    cards = sorted(CARDS.glob("*.md"))
    record(bool(cards), "Cards folder has cards", f"{len(cards)} cards")
    for card in cards:
        number = card.name[:2]
        body = card.read_text(encoding="utf-8")
        problems = []
        if f"cards/{card.name}" not in text:
            problems.append("not linked from README")
        first_source = SOURCE.search(body)
        if not first_source or "**Source:**" not in body.split("\n\n", 2)[1]:
            problems.append("no source line under the title")
        elif rows.get(number) != first_source.group(0):
            problems.append(f"source link differs from README row {number}")
        problems += [f"missing '{s}'" for s in SECTIONS if s not in body]
        if body.count("<details>") != 2:
            problems.append("needs exactly 2 check questions")
        blocks = MERMAID.findall(body)
        if not blocks:
            problems.append("no Mermaid diagram")
        for block in blocks:
            problems += mermaid_problems(block)
        record(not problems, f"Card {card.name}", "; ".join(problems))
    for block in MERMAID.findall(text):
        bad = mermaid_problems(block)
        record(not bad, "README diagram", "; ".join(bad))


def mermaid_problems(block: str) -> list[str]:
    lines = [line for line in block.splitlines() if line.strip()]
    problems = []
    if not lines or not lines[0].strip().startswith(DIAGRAM_TYPES):
        problems.append("diagram does not start with a diagram type")
    opened = sum(1 for line in lines if line.strip().startswith("subgraph "))
    closed = sum(1 for line in lines if line.strip() == "end")
    if opened > closed:
        problems.append("subgraph without end")
    for line in lines:
        if line.count('"') % 2:
            problems.append(f"unbalanced quotes: {line.strip()[:40]}")
    return problems


def check_gallery(rows: dict[str, str]) -> None:
    text = GALLERY.read_text(encoding="utf-8")
    listed = dict(ROW.findall(text))
    missing = sorted({f"{n:02d}" for n in range(1, ARTICLES + 1)} - listed.keys())
    record(not missing, f"Gallery lists articles 01 to {ARTICLES}", f"missing {missing}" if missing else "")
    differ = sorted(n for n, url in listed.items() if rows.get(n) != url)
    record(not differ, "Gallery links match the README table", f"differ: {differ}" if differ else "")
    try:
        tiles = [g.get("data-tile") for g in ET.parse(POSTER).getroot().iter("{http://www.w3.org/2000/svg}g")
                 if g.get("data-tile")]
        record(tiles == [f"{n:02d}" for n in range(1, ARTICLES + 1)], f"Poster has {ARTICLES} tiles in order",
               f"{len(tiles)} tiles")
    except (ET.ParseError, OSError) as exc:
        record(False, f"Poster has {ARTICLES} tiles in order", str(exc))
    proc = subprocess.run([sys.executable, str(HERE / "tools" / "build_gallery.py"), "--check"],
                          capture_output=True, text=True)
    record(proc.returncode == 0, "Poster matches tools/build_gallery.py", proc.stdout.strip())


def check_links() -> None:
    broken = []
    for md in [README, GALLERY, *sorted(CARDS.glob("*.md"))]:
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = urllib.parse.unquote(target.split("#", 1)[0])
            if path and not (md.parent / path).exists():
                broken.append(f"{md.relative_to(HERE)} -> {target}")
    record(not broken, "Relative links resolve", "; ".join(broken[:5]))


def render() -> None:
    mmdc = os.getenv("MMDC") or shutil.which("mmdc")
    if not mmdc:
        print("SKIP  Mermaid render  (mmdc not found: npm install -g @mermaid-js/mermaid-cli, or set MMDC)")
        return
    blocks = []
    for md in [README, *sorted(CARDS.glob("*.md"))]:
        blocks += [(md.name, b) for b in MERMAID.findall(md.read_text(encoding="utf-8"))]
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / "puppeteer.json"
        config.write_text('{"args": ["--no-sandbox"]}', encoding="utf-8")
        for i, (name, block) in enumerate(blocks):
            src, out = Path(tmp) / f"{i}.mmd", Path(tmp) / f"{i}.svg"
            src.write_text(block, encoding="utf-8")
            proc = subprocess.run([mmdc, "-q", "-p", str(config), "-i", str(src), "-o", str(out)],
                                  capture_output=True, text=True)
            if proc.returncode != 0 or not out.exists():
                failed.append(f"{name} diagram {i}")
    record(not failed, "Mermaid diagrams render", "; ".join(failed) or f"{len(blocks)} diagrams")


def main() -> int:
    rows = check_table()
    check_cards(rows)
    check_gallery(rows)
    check_links()
    if "--render" in sys.argv:
        render()
    passed = sum(ok for ok, _ in results)
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
