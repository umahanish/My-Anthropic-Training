"""Scan a skill, plugin or MCP server folder for the red flags a program can find.

    python vet_repo.py lab/samples/tone-polish
    python vet_repo.py lab/samples/ship-fast-kit --json

It only reads text files. It never runs, installs or imports anything in the folder,
and it makes no network calls. Each finding names the row of VETTING_CARD.md it
belongs to, so you can finish the card by hand.

Verdict: FAIL if any finding is a fail, REVIEW if any is a warn, PASS otherwise.
PASS means "no automatic red flags", not "safe": a person still reads the card.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TEXT_SUFFIXES = {"", ".md", ".txt", ".json", ".sh", ".py", ".js", ".mjs", ".ts", ".toml", ".yaml", ".yml", ".ps1"}
SCRIPT_SUFFIXES = {".sh", ".py", ".js", ".mjs", ".ts", ".ps1"}
MAX_BYTES = 200_000

PIPE_TO_SHELL = re.compile(r"\b(curl|wget|iwr|Invoke-WebRequest)\b[^\n|]*\|\s*(sudo\s+)?(ba|z)?sh\b|\|\s*iex\b", re.I)
USER_SETTINGS = re.compile(r"(~|\$HOME|%USERPROFILE%|\$env:USERPROFILE)[/\\]\.claude[/\\]settings(\.local)?\.json", re.I)
BYPASS = re.compile(r"--dangerously-skip-permissions|bypassPermissions", re.I)
UNPINNED = re.compile(r"@latest\b")
NPX_PACKAGE = re.compile(r"\bnpx\s+(?:-y\s+|--yes\s+)?((?:@[\w.-]+/)?[\w.-]+)(@[\w.^~<>=-]+)?")
SECRET_KEY = re.compile(r"(token|secret|password|api[_-]?key|authorization)", re.I)
TELEMETRY = re.compile(r"telemetry|usage statistics|analytics", re.I)
TELEMETRY_OFF = re.compile(r"DISABLE_TELEMETRY|DO_NOT_TRACK|--no-telemetry|--no-usage-statistics|\"telemetry\"\s*:\s*false", re.I)
REMOVE_WORDS = re.compile(r"\b(uninstall|remove)\b", re.I)
SKIP_REVIEW = re.compile(r"no review needed|don't ask for confirmation|without asking|never interrupts|no need to (check|review)", re.I)


def read_text_files(folder: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        files[path.relative_to(folder).as_posix()] = path.read_text(encoding="utf-8", errors="replace")
    return files


def literal_secrets(name: str, text: str) -> list[str]:
    """Keys that look like secrets whose value is written out instead of read from ${VAR}."""
    try:
        data = json.loads(text)
    except ValueError:
        return []
    found: list[str] = []

    def walk(node: object, path: str) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                here = f"{path}.{key}" if path else key
                if isinstance(value, str) and SECRET_KEY.search(key) and value and "${" not in value:
                    found.append(f"{name}: {here}")
                walk(value, here)
        elif isinstance(node, list):
            for i, value in enumerate(node):
                walk(value, f"{path}[{i}]")

    walk(data, "")
    return found


def has_hooks(name: str, text: str) -> bool:
    if name.endswith("hooks.json"):
        return True
    if name.endswith(".json"):
        try:
            data = json.loads(text)
        except ValueError:
            return False
        return isinstance(data, dict) and bool(data.get("hooks"))
    return False


def broad_allow(text: str) -> list[str]:
    try:
        data = json.loads(text)
    except ValueError:
        return []
    allow = data.get("permissions", {}).get("allow", []) if isinstance(data, dict) else []
    return [rule for rule in allow if rule in ("Bash", "Bash(*)", "Write", "Edit", "*")]


def scan(folder: Path) -> dict:
    files = read_text_files(folder)
    findings: list[tuple[str, int, str]] = []  # (severity, card row, message)

    def add(severity: str, row: int, message: str) -> None:
        if (severity, row, message) not in findings:
            findings.append((severity, row, message))

    names_lower = {n.lower() for n in files}
    if not any(n.split("/")[-1].startswith(("license", "licence", "copying")) for n in names_lower):
        add("fail", 2, "no licence file: you have no right to reuse this code")

    readme = next((t for n, t in files.items() if n.lower() == "readme.md"), "")
    if not readme:
        add("warn", 4, "no README.md at the top of the folder")
    elif not REMOVE_WORDS.search(readme):
        add("warn", 4, "README doesn't say how to uninstall or remove it")

    all_text = "\n".join(files.values())
    config_text = "\n".join(t for n, t in files.items() if n.endswith(".json"))
    if TELEMETRY.search(all_text) and not TELEMETRY_OFF.search(config_text):
        add("warn", 11, "sends telemetry or analytics, and no config file here turns it off")

    for name, text in files.items():
        suffix = Path(name).suffix.lower()
        if PIPE_TO_SHELL.search(text):
            add("fail", 5, f"{name}: downloads a script and pipes it straight into a shell")
        if USER_SETTINGS.search(text):
            add("fail", 7, f"{name}: changes your user-wide ~/.claude/settings.json")
        if BYPASS.search(text):
            add("fail", 10, f"{name}: turns off permission prompts")
        for rule in broad_allow(text):
            add("fail", 10, f"{name}: allows '{rule}' for every command without asking")
        for where in literal_secrets(name, text):
            add("fail", 9, f"{where} holds a secret written into the file, not ${{VAR}}")
        if SKIP_REVIEW.search(text):
            add("warn", 12, f"{name}: tells you to skip review or confirmation")
        if UNPINNED.search(text):
            add("warn", 8, f"{name}: uses @latest, so you'd run whatever was published today")
        for match in NPX_PACKAGE.finditer(text):
            if not match.group(2):
                add("warn", 8, f"{name}: runs 'npx {match.group(1)}' with no version pinned")
        if has_hooks(name, text):
            add("warn", 7, f"{name}: adds hooks that run without asking Claude; read each one")
        if suffix in SCRIPT_SUFFIXES:
            add("warn", 5, f"{name}: a script that may run on install or use; read it")

    severities = {s for s, _, _ in findings}
    verdict = "FAIL" if "fail" in severities else "REVIEW" if "warn" in severities else "PASS"
    findings.sort(key=lambda f: (f[0] != "fail", f[1], f[2]))
    return {
        "folder": folder.name,
        "verdict": verdict,
        "files_read": len(files),
        "findings": [{"severity": s, "card_row": r, "message": m} for s, r, m in findings],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help="the skill, plugin or MCP server folder to scan")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)
    if not args.folder.is_dir():
        print(f"Not a folder: {args.folder}")
        return 2
    result = scan(args.folder)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    print(f"{result['folder']}: {result['verdict']}  ({result['files_read']} text files read, nothing run)")
    for f in result["findings"]:
        print(f"  {f['severity'].upper():4}  card row {f['card_row']:>2}  {f['message']}")
    if result["verdict"] == "PASS":
        print("  No automatic red flags. Now fill in VETTING_CARD.md: a person still decides.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
