"""Run every offline check in the repository with one command.

    python programme/run_all_checks.py

What it runs (no API key, no network calls to Claude):
  1. Each module's own run_all_checks.py (Modules 6 to 10).
  2. Every Python Lab in Training/Python-Labs-2026 in --mock or --test mode.
  3. The root notebooks: every code cell compiles, the chat helpers accept the
     installed anthropic SDK's parameters, and no retired model id or
     rejected sampling parameter is left in active code.
  4. Relative links in programme/, the module READMEs and the root README.

A check whose packages are not installed is reported as SKIP with the
command that installs them. Set REQUIRE_ALL=1 (as CI does) to count a skip
as a failure. Set SKIP_CLAUDE_CLI=1 when the claude command is not installed.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAINING = ROOT / "Training"
REQUIRE_ALL = os.environ.get("REQUIRE_ALL") == "1"
TIMEOUT = 600

results: list[tuple[str, str, str]] = []  # (status, name, detail)


def record(status: str, name: str, detail: str = "") -> None:
    results.append((status, name, detail))
    line = f"{status:4} {name}"
    print(line + (f"  ({detail})" if detail else ""), flush=True)


def missing(modules: list[str]) -> list[str]:
    return [m for m in modules if importlib.util.find_spec(m) is None]


def skip(name: str, why: str) -> None:
    record("FAIL" if REQUIRE_ALL else "SKIP", name, why)


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    env.pop("ANTHROPIC_API_KEY", None)  # the checks must never spend money
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=TIMEOUT)


def tail(text: str, lines: int = 6) -> str:
    return " | ".join(text.strip().splitlines()[-lines:])


# 1. Module checks ---------------------------------------------------------
MODULES = [
    ("Module 6 MCP", "MCP", ["fastmcp"]),
    ("Module 7 Claude Code", "Claude-code", []),
    ("Module 7 model routing lesson", "Claude-code/Subagent-Model-Routing", []),
    ("Module 7 GitHub field guide", "Claude-code/GitHub-Field-Guide", []),
    ("Module 7 coding agent side by side", "Claude-code/Coding-Agent-Side-by-Side", []),
    ("Module 8 Agentic Systems", "Agentic Systems & Workflow Architecture", ["anthropic", "dotenv"]),
    ("Module 9 Enterprise", "Enterprise Integration & Deployment", []),
    ("Module 10 Observability", "Observability, Guardrails & the AI-Native Operating Model", []),
    ("Engineering visual guide", "Anthropic-Engineering-Visual-Guide", []),
    ("Consulting skills library", "Consulting-Skills", []),
]


def check_modules() -> None:
    for name, folder, needs in MODULES:
        path = TRAINING / folder
        lacking = missing(needs)
        if lacking:
            req = path / "requirements.txt"
            skip(name, f"needs {', '.join(lacking)}: python -m pip install -r \"{req.relative_to(ROOT)}\" "
                       "-c programme/constraints.txt")
            continue
        proc = run([sys.executable, "run_all_checks.py"], path)
        if proc.returncode == 0:
            record("PASS", name, tail(proc.stdout, 1))
        else:
            record("FAIL", name, tail(proc.stdout + proc.stderr))


# 2. Python Labs -------------------------------------------------------------
LAB_ARGS = {
    "lab05_hybrid_search.py": [],
    "lab06_contract_server.py": ["--test"],
    "lab06_mcp_security.py": ["--test"],
    "lab09_skill_scanner.py": [],
    "lab10_guardrails_and_evals.py": [],
}


def check_python_labs() -> None:
    folder = TRAINING / "Python-Labs-2026"
    before = set(folder.rglob("*"))
    try:
        _run_python_labs(folder)
    finally:  # the labs write reports and baselines; leave nothing behind
        for path in sorted(set(folder.rglob("*")) - before, reverse=True):
            if path.is_dir():
                path.rmdir()
            else:
                path.unlink()


def _run_python_labs(folder: Path) -> None:
    for lab in sorted(folder.glob("lab*.py")):
        args = LAB_ARGS.get(lab.name, ["--mock"])
        name = f"Python Labs {lab.name} {' '.join(args)}".strip()
        proc = run([sys.executable, lab.name, *args], folder)
        if proc.returncode == 0:
            record("PASS", name)
            continue
        found = re.search(r"No module named '([^']+)'", proc.stderr + proc.stdout)
        if found:
            skip(name, f"needs {found.group(1)}: python -m pip install -r "
                       "Training/Python-Labs-2026/requirements.txt -c programme/constraints.txt")
        else:
            record("FAIL", name, tail(proc.stdout + proc.stderr))


# 3. Root notebooks ----------------------------------------------------------
RETIRED_MODELS = re.compile(r"claude-sonnet-4-5|claude-3-|claude-2|claude-instant")
# Matched against a stripped line, so no trailing-space handling is needed (keeps the pattern linear).
REJECTED_PARAMS = re.compile(r"""["']?(?:temperature|top_p|top_k)["']?\s*[:=]\s*(?:temperature|top_p|top_k|[0-9.]+),?$""")


def code_lines(source: str) -> list[str]:
    """Code without comments and without notebook magics or shell lines."""
    out = []
    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith(("%", "!", "#")):
            continue
        out.append(line.split("  #")[0])
    return out


def fake_client():
    from types import SimpleNamespace as NS
    import inspect
    import anthropic

    signature = inspect.signature(anthropic.resources.messages.Messages.create)

    class Messages:
        def create(self, **kwargs):
            signature.bind(None, **kwargs)  # TypeError if a parameter is not accepted
            return NS(content=[NS(type="thinking", thinking=""), NS(type="text", text="ok")],
                      stop_reason="end_turn")

    return NS(messages=Messages())


def load_code_cells(nb_path: Path) -> list[dict]:
    cells = json.loads(nb_path.read_text(encoding="utf-8"))["cells"]
    return [c for c in cells if c.get("cell_type") == "code"]


def static_problems(nb_name: str, index: int, lines: list[str]) -> list[str]:
    """Compile errors, retired model names and sampling parameters in one cell."""
    problems = []
    try:
        compile("\n".join(lines), f"{nb_name} cell {index}", "exec",
                flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)  # Jupyter allows top-level await
    except SyntaxError as exc:
        problems.append(f"cell {index} does not compile: {exc.msg}")
    for line in lines:
        if RETIRED_MODELS.search(line):
            problems.append(f"cell {index} uses a retired model: {line.strip()}")
        if REJECTED_PARAMS.search(line.strip()):
            problems.append(f"cell {index} sends a sampling parameter: {line.strip()}")
    return problems


def chat_helper_problem(nb_name: str, index: int, source: str, lines: list[str]) -> str | None:
    """Run the cell's chat() helper against a fake client bound to the installed SDK."""
    namespace = {"client": fake_client(), "model": "claude-sonnet-5-5"}
    try:
        exec(compile("\n".join(lines), nb_name, "exec"), namespace)  # trusted course notebook
        signature = source.split("def chat(", 1)[1].split(")", 1)[0]
        kwargs = {"temperature": 0.5} if "temperature" in signature else {}
        namespace["chat"]([{"role": "user", "content": "hi"}], **kwargs)
    except Exception as exc:  # noqa: BLE001 - report any helper failure
        return f"cell {index} chat() fails with the installed SDK: {type(exc).__name__}: {exc}"
    return None


def notebook_problems(nb_path: Path, have_sdk: bool) -> list[str]:
    problems = []
    for index, cell in enumerate(load_code_cells(nb_path)):
        source = "".join(cell.get("source", []))
        lines = code_lines(source)
        problems += static_problems(nb_path.name, index, lines)
        if have_sdk and "def chat(" in source:
            problem = chat_helper_problem(nb_path.name, index, source, lines)
            if problem:
                problems.append(problem)
    return problems


def check_notebooks() -> None:
    have_sdk = not missing(["anthropic"])
    for nb_path in sorted(ROOT.glob("*.ipynb")):
        name = f"Notebook {nb_path.name}"
        try:
            problems = notebook_problems(nb_path, have_sdk)
        except (OSError, ValueError, KeyError) as exc:
            record("FAIL", name, f"not valid notebook JSON: {exc}")
            continue
        if problems:
            record("FAIL", name, "; ".join(problems[:3]))
        else:
            record("PASS", name, "" if have_sdk else "compiled; SDK check skipped, anthropic not installed")


# 4. Links -------------------------------------------------------------------
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def link_targets() -> list[Path]:
    files = sorted((ROOT / "programme").rglob("*.md")) + [ROOT / "README.md"]
    files += sorted(TRAINING.glob("*/README.md"))
    return files


def check_links() -> None:
    broken = []
    for md in link_targets():
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = urllib.parse.unquote(target.split("#", 1)[0])
            if path and not (md.parent / path).exists():
                broken.append(f"{md.relative_to(ROOT)} -> {target}")
    if broken:
        record("FAIL", "Relative links", "; ".join(broken[:5]) + (f" and {len(broken) - 5} more" if len(broken) > 5 else ""))
    else:
        record("PASS", "Relative links", f"{len(link_targets())} files")


def main() -> int:
    print(f"Python {sys.version.split()[0]} at {sys.executable}\n")
    check_modules()
    check_python_labs()
    check_notebooks()
    check_links()
    counts = {s: sum(1 for r in results if r[0] == s) for s in ("PASS", "FAIL", "SKIP")}
    print(f"\n{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
