"""Trainer pre-flight for Lesson 7.5b (GitHub field guide).

    python run_all_checks.py

Proves the scanner gives the expected verdict for each sample (and that the Step 2
fix turns docs-helper into a pass), that the config checker passes the reference
answer and fails the starter and common mistakes, that VERDICTS.md lists all 25
poster repos with matching totals, and that the lesson's links and diagram are
sound. No API key, no network, no Node.js, nothing left behind.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAMPLES = HERE / "lab" / "samples"
SOLUTION = HERE / "solution"
DOCS = ["README.md", "LAB.md", "VERDICTS.md", "VETTING_CARD.md", "TRAINER_NOTES.md"]
LINK = re.compile(r"\]\(([^)\s]+)\)")
EXPECTED = {"tone-polish": "PASS", "docs-helper": "REVIEW", "ship-fast-kit": "FAIL", "repo-buddy": "FAIL"}

sys.path.insert(0, str(HERE))
import check_config  # noqa: E402  (local module, path set above)
import vet_repo  # noqa: E402

results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{': ' + detail if detail else ''}")


def check_scanner(tmp: Path) -> None:
    for name, want in EXPECTED.items():
        got = vet_repo.scan(SAMPLES / name)["verdict"]
        record(f"scanner: {name} is {want}", got == want, f"got {got}")

    fixed = tmp / "my-docs-helper"
    shutil.copytree(SAMPLES / "docs-helper", fixed)
    mcp_path = fixed / ".mcp.json"
    data = json.loads(mcp_path.read_text(encoding="utf-8"))
    server = data["mcpServers"]["docs-helper"]
    server["args"] = ["-y", "docs-helper-mcp@2.3.1"]
    server["env"]["DO_NOT_TRACK"] = "1"
    mcp_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    got = vet_repo.scan(fixed)["verdict"]
    record("scanner: Step 2 fix turns docs-helper into PASS", got == "PASS", f"got {got}")

    rows = {f["card_row"] for f in vet_repo.scan(SAMPLES / "ship-fast-kit")["findings"] if f["severity"] == "fail"}
    record("scanner: ship-fast-kit fails on licence, pipe-to-shell and user settings", {2, 5, 7} <= rows, str(sorted(rows)))
    rows = {f["card_row"] for f in vet_repo.scan(SAMPLES / "repo-buddy")["findings"] if f["severity"] == "fail"}
    record("scanner: repo-buddy fails on pasted token and no prompts", {9, 10} <= rows, str(sorted(rows)))


def write_project(root: Path, mcp: dict, settings: dict) -> Path:
    (root / ".claude").mkdir(parents=True, exist_ok=True)
    (root / ".mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
    (root / ".claude" / "settings.json").write_text(json.dumps(settings), encoding="utf-8")
    return root


def config_ok(project: Path) -> bool:
    return all(ok for ok, _ in check_config.check(project))


def check_config_checker(tmp: Path) -> None:
    record("config: reference answer passes", config_ok(SOLUTION))

    starter = tmp / "starter"
    check_config.init(starter)
    fails = sum(1 for ok, _ in check_config.check(starter) if not ok)
    record("config: starter fails 9 checks (as LAB.md says)", fails == 9, f"{fails} fail")

    mcp = json.loads((SOLUTION / ".mcp.json").read_text(encoding="utf-8"))
    settings = json.loads((SOLUTION / ".claude" / "settings.json").read_text(encoding="utf-8"))

    windows = copy.deepcopy(mcp)
    for name in ("context7", "playwright"):
        server = windows["mcpServers"][name]
        server["args"] = ["/c", "npx", *server["args"]]
        server["command"] = "cmd"
    record("config: Windows 'cmd /c npx' form passes", config_ok(write_project(tmp / "win", windows, settings)))

    def mutated(label: str, change) -> None:
        m, s = copy.deepcopy(mcp), copy.deepcopy(settings)
        change(m, s)
        record(f"config: catches {label}", not config_ok(write_project(tmp / label.replace(" ", "-"), m, s)))

    mutated("@latest", lambda m, s: m["mcpServers"]["playwright"]["args"].__setitem__(1, "@playwright/mcp@latest"))
    mutated("missing --isolated", lambda m, s: m["mcpServers"]["playwright"]["args"].remove("--isolated"))
    mutated("write-capable github url", lambda m, s: m["mcpServers"]["github"].__setitem__("url", "https://api.githubcopilot.com/mcp/"))
    mutated("pasted github token", lambda m, s: m["mcpServers"]["github"]["headers"].__setitem__("Authorization", "Bearer abc123"))
    mutated("pasted context7 key", lambda m, s: m["mcpServers"]["context7"]["args"].__setitem__(3, "abc123"))
    mutated("Bash(*) allow", lambda m, s: s["permissions"]["allow"].append("Bash(*)"))
    mutated("bypassPermissions", lambda m, s: s["permissions"].__setitem__("defaultMode", "bypassPermissions"))
    mutated("no .env deny", lambda m, s: s["permissions"].__setitem__("deny", ["mcp__playwright__browser_file_upload"]))
    mutated("no MCP deny", lambda m, s: s["permissions"].__setitem__("deny", ["Read(./.env)"]))


def check_verdicts() -> None:
    text = (HERE / "VERDICTS.md").read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if line.startswith("| ") and "github.com" in line]
    record("verdicts: 25 poster repos listed", len(rows) == 25, f"{len(rows)} rows")
    counts = Counter(re.sub(r"\*", "", row.split("|")[6]).strip().split()[0] for row in rows)
    totals = {m.group(1): int(m.group(2)) for m in re.finditer(r"^\| (Keep|Maybe|Skip) \| (\d+) \|", text, re.M)}
    record("verdicts: totals table matches the rows", dict(counts) == totals, f"rows {dict(counts)}, totals {totals}")
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    words = {"Keep": "7 are worth teaching", "Maybe": "5 are useful", "Skip": "13 are good tools"}
    record("verdicts: README numbers match", all(words[k] in readme and counts[k] == int(words[k].split()[0]) for k in words))


def check_links_and_diagram() -> None:
    broken = []
    for doc in DOCS:
        for target in LINK.findall((HERE / doc).read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            path = target.split("#", 1)[0].replace("%20", " ").replace("%26", "&")
            if path and not (HERE / path).exists():
                broken.append(f"{doc} -> {target}")
    record("links: every relative link resolves", not broken, "; ".join(broken))
    try:
        ET.parse(HERE / "images" / "field-guide-map.svg")
        record("diagram: SVG is well-formed", True)
    except ET.ParseError as err:
        record("diagram: SVG is well-formed", False, str(err))


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        check_scanner(Path(tmp))
        check_config_checker(Path(tmp))
    check_verdicts()
    check_links_and_diagram()
    failed = [name for name, ok, _ in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
