"""Lab 6.2, Path A: run Claude Code's agent loop from a script with your Claude Pro login.

    python headless_demo.py --dry-run                  # shows the command, runs nothing
    python headless_demo.py                            # real run in ~/sdk-lab, uses your Pro plan
    python headless_demo.py --lab claude-code-lab --opus

--lab is the NAME of a lab folder in your home folder (made with setup_lab.py).

This calls `claude -p` (non-interactive, or "headless", mode). It is the same agent
loop as the Agent SDK in sdk_demo.py, but it signs in the way your terminal does,
so a Claude Pro plan is enough and no API key is needed.

Before a real run it checks that ANTHROPIC_API_KEY is NOT set: if it is, Claude Code
bills the API account instead of your plan. Pass --allow-api-key if that's what you want.
Works the same on Windows, macOS and Linux.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROMPT = ("Review contract_alerts.py for bugs that would give wrong results. "
          "Fix any you find, run python -m pytest -q, and show the output.")

MODEL_SONNET = "sonnet"   # quick, and uses less of a Pro plan's allowance
MODEL_OPUS = "opus"

# Pre-approved tools. Bash() covers macOS, Linux and Git Bash on Windows;
# PowerShell() covers Windows machines where Claude Code uses PowerShell.
ALLOWED_TOOLS = ["Read", "Edit", "Glob", "Grep",
                 "Bash(python -m pytest *)", "PowerShell(python -m pytest *)"]


def build_command(claude: str, max_turns: int, model: str) -> list[str]:
    return [
        claude, "-p", PROMPT,
        "--output-format", "json",           # one JSON object at the end, easy to read from code
        "--permission-mode", "acceptEdits",  # file edits go ahead without asking
        "--allowedTools", ",".join(ALLOWED_TOOLS),
        "--max-turns", str(max_turns),       # stop a runaway loop
        "--model", model,                    # sonnet uses less of your Pro limit than opus
    ]


def turn_limit(text: str) -> int:
    value = int(text)
    if not 1 <= value <= 50:
        raise argparse.ArgumentTypeError("choose a number from 1 to 50")
    return value


def find_lab(name: str) -> Path | None:
    """Return the folder in your home folder whose name is exactly `name`, or None.

    The folder is picked from a listing of your home folder, so a typed path can
    never point the run anywhere else.
    """
    for folder in Path.home().iterdir():
        if folder.is_dir() and folder.name == name and (folder / "contract_alerts.py").exists():
            return folder
    return None


def summarize(raw: str) -> tuple[bool, str]:
    """Turn the JSON that `claude -p --output-format json` prints into (ok, text)."""
    try:
        data = json.loads(raw.strip().splitlines()[-1]) if raw.strip() else {}
    except json.JSONDecodeError:
        return False, f"Not JSON. Claude Code printed:\n{raw.strip()[:500]}"
    if not data:
        return False, "Claude Code printed nothing."
    result = str(data.get("result", "")).strip()
    turns = data.get("num_turns", "?")
    denied = len(data.get("permission_denials") or [])
    if data.get("is_error"):
        return False, f"Claude Code reported an error after {turns} turn(s): {result}"
    lines = [result, "", f"Done: turns={turns}, permission denials={denied}"]
    if denied:
        lines.append("Some steps were refused because they weren't in the allowed list. That is the guardrail working.")
    return True, "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Headless Claude Code demo (Pro plan, no API key).")
    parser.add_argument("--lab", default="sdk-lab", help="name of a lab folder in your home folder (default sdk-lab)")
    parser.add_argument("--max-turns", type=turn_limit, default=15, help="1 to 50 (default 15)")
    parser.add_argument("--opus", action="store_true", help="use Opus instead of Sonnet (uses more of your allowance)")
    parser.add_argument("--dry-run", action="store_true", help="print the command and stop")
    parser.add_argument("--allow-api-key", action="store_true",
                        help="run even if ANTHROPIC_API_KEY is set (bills your API account)")
    args = parser.parse_args()

    claude = shutil.which("claude") or "claude"
    model = MODEL_OPUS if args.opus else MODEL_SONNET
    command = build_command(claude, args.max_turns, model)
    lab = find_lab(args.lab)

    if args.dry_run:
        print(f"folder: {lab or 'not made yet: ~/' + args.lab}")
        print("command:", " ".join(f'"{part}"' if " " in part else part for part in command))
        print(f"allowed tools: {', '.join(ALLOWED_TOOLS)}")
        if os.environ.get("ANTHROPIC_API_KEY"):
            print("warning: ANTHROPIC_API_KEY is set, so a real run would bill the API, not your Pro plan")
        return

    if os.environ.get("ANTHROPIC_API_KEY") and not args.allow_api_key:
        sys.exit("ANTHROPIC_API_KEY is set, so Claude Code would bill your API account instead of your Pro plan.\n"
                 "Remove it first:  macOS/Linux: unset ANTHROPIC_API_KEY   PowerShell: Remove-Item Env:ANTHROPIC_API_KEY\n"
                 "Or run again with --allow-api-key if you mean to use the API.")
    if lab is None:
        sys.exit(f"No lab project called {args.lab} in your home folder. Make one: python setup_lab.py --dest ~/{args.lab}")
    if not shutil.which("claude"):
        sys.exit("The claude command isn't on your PATH. Install Claude Code first (Lab 1.1).")

    print(f"Running Claude Code in {lab} (up to {args.max_turns} turns, model {model})...")
    proc = subprocess.run(command, cwd=lab, capture_output=True, text=True, timeout=900, check=False)
    ok, text = summarize(proc.stdout or proc.stderr)
    print(text)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
