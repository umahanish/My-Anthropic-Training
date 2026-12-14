"""Create your own copy of the Module 7 lab project, ready for Claude Code.

    python setup_lab.py                       # creates ~/claude-code-lab
    python setup_lab.py --dest C:\\labs\\cc    # or any folder you choose
    python setup_lab.py --force               # start again from a clean copy

The copy is a fresh git repository with one commit, so Claude Code can show
diffs, commit, and you can always get back to the start.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "lab-repo"
DEFAULT_DEST = Path.home() / "claude-code-lab"
IGNORE = shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc")


def git(dest: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=dest, check=True, capture_output=True, text=True)


def make_copy(dest: Path, force: bool) -> None:
    if dest.exists():
        if not force:
            sys.exit(f"{dest} already exists. Use it as it is, or run again with --force to start over.")
        shutil.rmtree(dest)
    shutil.copytree(SOURCE, dest, ignore=IGNORE)


def init_repo(dest: Path) -> None:
    if shutil.which("git") is None:
        sys.exit("git is not installed. Install Git (Windows: Git for Windows), then run this again.")
    git(dest, "init", "-q")
    git(dest, "checkout", "-q", "-b", "main")
    git(dest, "add", ".")
    git(dest, "-c", "user.name=Lab Setup", "-c", "user.email=lab@example.com",
        "commit", "-q", "-m", "Starting point for Module 7 labs")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create the Module 7 lab project.")
    parser.add_argument("--dest", type=Path, default=DEFAULT_DEST, help=f"folder to create (default {DEFAULT_DEST})")
    parser.add_argument("--force", action="store_true", help="delete the folder first if it exists")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()

    make_copy(dest, args.force)
    init_repo(dest)
    print(f"Lab project ready: {dest}")
    print("Next:")
    print(f"  cd \"{dest}\"")
    print("  python -m pip install -r requirements.txt")
    print("  python -m pytest -q        # expect: 1 failed, 4 passed")
    print("  claude --permission-mode manual")


if __name__ == "__main__":
    main()
