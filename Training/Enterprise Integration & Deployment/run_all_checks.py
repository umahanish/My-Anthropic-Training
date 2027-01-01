#!/usr/bin/env python3
"""Trainer pre-flight for Module 9. Run it on the classroom image before a session.

    python run_all_checks.py

It checks that every reference solution passes the step checker, that every starter fails cleanly
(with a TODO, not a crash), that the example scripts run, that the data and SVG files parse, and that
every relative link in the Markdown files points at a file that exists, and that the Pro Lab P4
skill packager builds a ZIP. It also plays a first-time student on a copy of labs/ (untouched files,
steps done out of order, a commented-out def line, a JSON typo, exit() in a step, the full answers)
and checks that every case gets a plain message and never a traceback.
Standard library only: no API key, no network.
"""
from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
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
    proc = run([CHECK, "all", "--solution"], LABS)
    record(proc.returncode == 0, "every reference solution passes check.py", proc.stdout[-600:])


def check_starters() -> None:
    for lab in ("lab1", "lab2", "lab3", "lab4", "lab5"):
        proc = run([CHECK, lab, "--step", "1"], LABS)
        ok = proc.returncode == 1 and f"[TODO] {lab} step 1" in proc.stdout
        record(ok, f"{lab} starter fails cleanly at step 1", (proc.stdout + proc.stderr)[-400:])


CHECK = "check.py"
STUDENT_STEPS = {"lab1": ["cost_per_call", "monthly_cost", "pick_config", "savings_vs_baseline"],
                 "lab2": ["roles_of", "has_feature", "connector_policy", "admin_access", "spend_limit"],
                 "lab3": ["score", "can_read", "identity_for", "ask_your_org"],
                 "lab4": ["find_urls", "hidden_urls", "review", "verdict", "extra_rules"],
                 "lab5": ["layer_value", "merged_rules", "effective_settings", "decision"]}
STEP_TOTALS = {"lab1": 4, "lab2": 6, "lab3": 5, "lab4": 5, "lab5": 5}
LAB_FILES = {"lab1": "lab1_model_choice", "lab2": "lab2_governance", "lab3": "lab3_enterprise_search",
             "lab4": "lab4_skill_review", "lab5": "lab5_managed_settings"}


def _is_kept(node: ast.stmt, defined: set[str]) -> bool:
    """A solution statement the swapped-in functions may need: labkit imports, helpers, constants."""
    if isinstance(node, ast.ImportFrom):
        return node.module == "labkit"
    if isinstance(node, ast.FunctionDef):
        return node.name not in defined
    if isinstance(node, ast.Assign):
        return any(isinstance(t, ast.Name) and t.id not in defined for t in node.targets)
    return False


def swap(starter: str, solution: str, names: list[str]) -> str:
    """The starter text with the named functions replaced by the solution's versions, plus the
    solution's own imports and helpers those functions need."""
    sol_lines, lines = solution.splitlines(), starter.splitlines()
    sol_tree, tree = ast.parse(solution), ast.parse(starter)
    sol_funcs = {n.name: n for n in sol_tree.body if isinstance(n, ast.FunctionDef)}
    defined = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    defined |= {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    extra = [line for node in sol_tree.body if _is_kept(node, defined)
             for line in sol_lines[node.lineno - 1:node.end_lineno]]
    funcs = sorted((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names),
                   key=lambda n: n.lineno, reverse=True)
    for node in funcs:
        ref = sol_funcs[node.name]
        lines[node.lineno - 1:node.end_lineno] = sol_lines[ref.lineno - 1:ref.end_lineno]
    first_def = min(n.lineno for n in tree.body if isinstance(n, ast.FunctionDef)) - 1
    lines[first_def:first_def] = extra + [""]
    return "\n".join(lines) + "\n"


def scenario(folder: Path, label: str, args: list[str], must: list[str], code: int | None = None) -> None:
    """Run a command in the student copy; it must print every `must` text, no traceback, and the exit code."""
    proc = run(args, folder)
    out = proc.stdout + proc.stderr
    ok = all(m in out for m in must) and "Traceback" not in out and (code is None or proc.returncode == code)
    record(ok, f"student path: {label}", out[-500:])


def student_lab_paths(copy: Path, lab: str) -> None:
    """Untouched starter, step 1 written, step 3 written alone, every code step written."""
    funcs, name = STUDENT_STEPS[lab], LAB_FILES[lab]
    path = copy / f"{name}.py"
    starter = path.read_text(encoding="utf-8")
    solution = (copy / "solutions" / f"{name}.py").read_text(encoding="utf-8")
    scenario(copy, f"{lab} untouched: check shows TODO and where to start", [CHECK, lab],
             [f"[TODO] {lab} step 1", "Next: step 1", "line "], 1)
    scenario(copy, f"{lab} untouched: running the lab file explains, no traceback", [f"{name}.py"],
             ["Not ready yet", f"python check.py {lab}"], 1)
    path.write_text(swap(starter, solution, funcs[:1]), encoding="utf-8")
    scenario(copy, f"{lab} step 1 written: it passes", [CHECK, lab, "--step", "1"], [f"[PASS] {lab} step 1"], 0)
    path.write_text(swap(starter, solution, funcs[2:3]), encoding="utf-8")
    scenario(copy, f"{lab} step 3 written before 1 and 2: it says which step to do first",
             [CHECK, lab, "--step", "3"], [f"{lab} step 3", "Do the steps in order"])
    path.write_text(swap(starter, solution, funcs), encoding="utf-8")
    scenario(copy, f"{lab} all code steps written: they all pass", [CHECK, lab],
             [f"{len(funcs)} of {STEP_TOTALS[lab]} steps pass"])
    path.write_text(starter, encoding="utf-8")


def student_mistakes(copy: Path) -> None:
    """The mistakes seen in class: step 3 before step 2, a commented-out def, exit(), a syntax error."""
    lab1 = copy / "lab1_model_choice.py"
    starter = lab1.read_text(encoding="utf-8")
    solution = (copy / "solutions" / "lab1_model_choice.py").read_text(encoding="utf-8")
    cases = [
        ("lab1 step 3 needs step 2: [WAIT] names step 2", swap(starter, solution, ["cost_per_call", "pick_config"]),
         "3", ["[WAIT] lab1 step 3", "monthly_cost from step 2", "step 1 PASS, step 2 TODO"]),
        ("lab1 commented-out def line is named plainly", starter.replace("def pick_config(", "# def pick_config("),
         "3", ["def pick_config(...):  is missing or commented out"]),
        ("lab1 exit() inside a step still prints a result",
         starter.replace("# YOUR CODE FOR STEP 1 GOES HERE.", "exit()  #"), "1", ["[FAIL] lab1 step 1", "exit()"]),
        ("lab1 Haiku rule below the return: the hint says the if never runs",
         starter.replace('    # YOUR CODE FOR STEP 1 GOES HERE. Then delete the raise line below.\n', "").replace(
             '    raise NotImplementedError("STEP 1: look up the prices, apply the Haiku long-prompt rule, return the '
             'cost")  # <- DELETE this line',
             "    price_in, price_out = labkit.PRICES[model]\n"
             "    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000\n"
             "    if model == 'claude-haiku-5-5' and input_tokens > labkit.HAIKU_LONG_PROMPT_TOKENS:\n"
             "        price_in, price_out = labkit.HAIKU_LONG_PROMPT_PRICES"),
         "1", ["never runs", "comes after the return"]),
        ("lab1 code written but raise line kept: the note says delete it",
         starter.replace("# YOUR CODE FOR STEP 1 GOES HERE.", "price = 1  #"), "1", ["raise NotImplementedError(...)  line is still"]),
        ("lab1 NameError from a spelling mix-up is explained",
         swap(starter, solution, ["cost_per_call"]).replace(
             '    # YOUR CODE FOR STEP 2 GOES HERE. Then delete the raise line below.\n', "").replace(
             '    raise NotImplementedError("STEP 2: use cost_per_call and the effort multiplier")  # <- DELETE this line',
             '    model, effort = config.split("@")\n    out_tokens = route["output_tokens"] * EFFORT_MULTIPLIER[effort]\n'
             '    return cost_per_call(model, route["input_tokens"], output_tokens) * route["calls_per_month"]'),
         "2", ["NameError means the code uses `output_tokens` but never set it"]),
        ("lab1 syntax error names the line",
         starter.replace("def monthly_cost(route: dict, config: str) -> float:",
                         "def monthly_cost(route: dict, config: str) -> float"), "1", ["has a mistake on line"]),
    ]
    for label, text, step, must in cases:
        lab1.write_text(text, encoding="utf-8")
        scenario(copy, label, [CHECK, "lab1", "--step", step], must, 1)
    lab1.write_text(starter, encoding="utf-8")


def student_json_and_answers(copy: Path) -> None:
    """A JSON typo in Lab 3's file, the start page, and the full answers copied in."""
    data = copy / "data" / "search_connectors.json"
    data.write_text(data.read_text(encoding="utf-8").rstrip()[:-1] + ",}\n", encoding="utf-8")
    scenario(copy, "lab3 JSON typo in step 5 is explained", [CHECK, "lab3", "--step", "5"], ["isn't valid JSON"], 1)
    scenario(copy, "a JSON typo in one lab doesn't stop lab1", [CHECK, "lab1", "--step", "1"], ["[TODO] lab1"], 1)
    scenario(copy, "no arguments: says where to start", [CHECK], ["START HERE", "Start with:  python check.py lab1"], 1)
    for name in LAB_FILES.values():
        shutil.copy(copy / "solutions" / f"{name}.py", copy / f"{name}.py")
    for name in ("rollout_design.json", "search_connectors.json", "engineering_managed_settings.json"):
        shutil.copy(copy / "solutions" / name, copy / "data" / name)
    scenario(copy, "full answers copied in: every lab passes", [CHECK, "all"], ["All labs pass."], 0)


def check_student_paths() -> None:
    """Play a first-time student on a copy of labs/: untouched starters, one step written, a later step
    that needs an unwritten earlier one, a commented-out def line, a JSON typo, exit() in a step, and the
    full answers copied in. The copy lives in a folder with spaces and an '&', like the real one."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "Enterprise Integration & Deployment" / "labs"
        shutil.copytree(LABS, copy, ignore=shutil.ignore_patterns("__pycache__"))
        for lab in STUDENT_STEPS:
            student_lab_paths(copy, lab)
        student_mistakes(copy)
        student_json_and_answers(copy)


FINISHED = re.compile(r"<!-- finished-code (lab\d) step (\d) -->\n```(python|json)\n(.*?)\n```", re.S)
JSON_STEPS = {("lab2", "6"): "rollout_design.json", ("lab3", "5"): "search_connectors.json",
              ("lab5", "5"): "engineering_managed_settings.json"}


def paste_function(text: str, code: str) -> str:
    """Replace the function that `code` defines, from its def line to its last line, as a student would."""
    name = code.split("(", 1)[0].split()[-1]
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
    lines = text.splitlines()
    lines[node.lineno - 1:node.end_lineno] = code.splitlines()
    return "\n".join(lines) + "\n"


def check_readme_code() -> None:
    """Paste every finished-code block from labs/README.md into a fresh copy, in order, and check each step."""
    blocks = FINISHED.findall((LABS / "README.md").read_text(encoding="utf-8"))
    record(len(blocks) == 25, f"labs/README.md has finished code for all 25 steps (found {len(blocks)})")
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "Enterprise Integration & Deployment" / "labs"
        shutil.copytree(LABS, copy, ignore=shutil.ignore_patterns("__pycache__"))
        for lab, step, kind, code in blocks:
            if kind == "json":
                (copy / "data" / JSON_STEPS[lab, step]).write_text(code + "\n", encoding="utf-8")
            else:
                path = copy / f"{LAB_FILES[lab]}.py"
                path.write_text(paste_function(path.read_text(encoding="utf-8"), code), encoding="utf-8")
            scenario(copy, f"README finished code for {lab} step {step} passes", [CHECK, lab, "--step", step],
                     [f"[PASS] {lab} step {step}"], 0)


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
    check_student_paths()
    check_readme_code()
    check_scripts()
    check_skill_zip()
    check_files()
    check_links()
    failed = [label for ok, label in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
