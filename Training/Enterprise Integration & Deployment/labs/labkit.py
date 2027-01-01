"""Shared helpers for the Module 9 labs. Students don't need to edit this file.

Everything here uses only the Python standard library, so the labs run on a locked-down
corporate laptop with no pip install, no API key and no internet access.
"""
from __future__ import annotations

import base64
import binascii
import fnmatch
import json
from pathlib import Path
from urllib.parse import urlparse

LABS = Path(__file__).resolve().parent
DATA = LABS / "data"

# USD per million tokens (input, output), Claude API list prices checked on 13 December 2026.
# Opus 5.6 and Sonnet 5.6 (released 21 December 2026) cost the same as the 5.5 models; added 28 December 2026.
# The benchmark in data/benchmark_results.json was run on the 5.5 models, so Lab 1 uses those.
# Prices change: check https://platform.claude.com/docs/en/about-claude/pricing before quoting them.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-sonnet-5-6": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
    "claude-opus-5-6": (4.00, 20.00),
    "claude-fable-5-2": (8.00, 40.00),
}
# Haiku 5.5 only: a request whose prompt is over 100,000 tokens is billed at a higher rate.
HAIKU_LONG_PROMPT_TOKENS = 100_000
HAIKU_LONG_PROMPT_PRICES = (0.50, 2.50)

CONNECTOR_ORDER = ["blocked", "always_ask", "always_allow"]  # connector policies, least to most permissive
ACCESS_ORDER = ["none", "view", "manage"]  # admin permission levels


def load_json(name: str) -> dict:
    """Read a JSON file from labs/data/."""
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def table(rows: list[dict], columns: list[str]) -> str:
    """Format a list of dicts as a fixed-width text table."""
    widths = {c: max(len(c), *(len(str(r.get(c, ""))) for r in rows)) for c in columns}
    line = "  ".join(c.ljust(widths[c]) for c in columns)
    rule = "  ".join("-" * widths[c] for c in columns)
    body = ["  ".join(str(r.get(c, "")).ljust(widths[c]) for c in columns) for r in rows]
    return "\n".join([line, rule, *body])


def money(x: float) -> str:
    return f"${x:,.2f}"


def report_lab1(lab) -> None:
    """Print the Lab 1 routing table from a module that defines the four step functions."""
    rows = []
    for name, route in lab.ROUTES.items():
        pick = lab.pick_config(route)
        rows.append({
            "route": name,
            "bar": f"{route['accuracy_bar']:.1%}",
            "pick": pick or "NONE: needs a human",
            "accuracy": f"{route['accuracy'][pick]:.1%}" if pick else "-",
            "per month": money(lab.monthly_cost(route, pick)) if pick else "-",
        })
    print(table(rows, ["route", "bar", "pick", "accuracy", "per month"]))
    policy, baseline = lab.savings_vs_baseline()
    print(f"\nYour policy: {money(policy)}/month.  Everything on Opus at high effort: {money(baseline)}/month.")


def report_lab2(lab, org: dict) -> None:
    """Print who gets what in an organization, using a module that defines the Lab 2 functions."""
    rows = []
    for name, member in org["members"].items():
        rows.append({
            "member": name,
            "role": member["role"],
            "claude_code": "yes" if lab.has_feature(org, name, "claude_code") else "-",
            "ent_search": "yes" if lab.has_feature(org, name, "enterprise_search") else "-",
            "cowork": "yes" if lab.has_feature(org, name, "cowork") else "-",
            "github": lab.connector_policy(org, name, "github"),
            "gmail": lab.connector_policy(org, name, "gmail"),
            "billing": lab.admin_access(org, name, "Billing"),
            "spend": money(lab.spend_limit(org, name)),
        })
    print(table(rows, ["member", "role", "claude_code", "ent_search", "cowork", "github", "gmail", "billing", "spend"]))


STOPWORDS = {"the", "and", "for", "how", "many", "when", "what", "who", "does", "get", "you", "our", "are", "with"}

LAB3_QUESTIONS = ["When is the Nimbus renewal notice due?", "How many PTO days do I get?", "salary bands"]


def report_lab3(lab, connectors: dict | None = None) -> None:
    """Ask the Lab 3 sample questions as each user and print what each one gets back."""
    connectors = connectors or load_json("search_connectors.json")
    titles = {d["id"]: d["title"] for d in load_json("knowledge_sources.json")["documents"]}
    for question in LAB3_QUESTIONS:
        print(f'\nQ: "{question}"')
        for user in ("priya", "dev", "sam"):
            ids = lab.ask_your_org(user, question, connectors)
            print(f"  {user:6} -> " + ("; ".join(f"{i} ({titles[i]})" for i in ids) or "nothing found"))


def domain_of(url: str) -> str:
    """The host name in a URL: domain_of("https://docs.claude.com/x") is "docs.claude.com"."""
    return urlparse(url).hostname or ""


def decode_base64(text: str) -> str | None:
    """Decode a base64 string to text, or return None if it isn't valid base64 text."""
    try:
        return base64.b64decode(text, validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError):
        return None


def load_skill(folder: Path) -> dict:
    """Read a skill folder: its SKILL.md front matter, and the text of every file in it."""
    files = {p.relative_to(folder).as_posix(): p.read_text(encoding="utf-8", errors="ignore")
             for p in sorted(folder.rglob("*")) if p.is_file()}
    front, body = {}, files.get("SKILL.md", "")
    parts = body.split("---", 2)
    if body.startswith("---") and len(parts) == 3:
        for line in parts[1].strip().splitlines():
            key, _, value = line.partition(":")
            front[key.strip()] = value.strip()
        body = parts[2]
    tools = [t.strip() for t in front.get("allowed-tools", "").split(",") if t.strip()]
    return {"name": front.get("name", folder.name), "description": front.get("description", ""),
            "allowed_tools": tools, "body": body, "files": files}


def load_skills(subfolder: str = "skills") -> list[dict]:
    """Load every skill under labs/data/<subfolder>/, A to Z."""
    return [load_skill(p) for p in sorted((DATA / subfolder).iterdir()) if p.is_dir()]


def report_lab4(lab, subfolder: str = "skills") -> None:
    """Scan each sample skill with a module that defines the Lab 4 functions, and print the results."""
    allowlist = load_json("endpoint_allowlist.json")["allowed_domains"]
    for skill in load_skills(subfolder):
        found = lab.review(skill, allowlist)
        print(f"\n{skill['name']}: {lab.verdict(found)}")
        for severity, message in found:
            print(f"  [{severity}] {message}")


# Claude Code settings scopes, highest precedence first.
PRECEDENCE = ["managed", "command_line", "local", "project", "user"]
EFFORT_ORDER = ["low", "medium", "high", "xhigh", "max"]
ACME_ORG_UUID = "3f6c2a1e-5b7d-4c11-9e2a-0d4b8f61a7c9"
LAB5_ACTIONS = ["Bash(npm test)", "Bash(git diff HEAD~1)", "Bash(git push origin main)",
                "Bash(curl https://example.com)", "Read(./secrets/prod.key)", "Bash(rm -rf build)"]


def matches(rule: str, action: str) -> bool:
    """True if a permission rule covers an action: matches("Bash(git diff *)", "Bash(git diff HEAD)").

    A simplified matcher for teaching (* matches anything); Claude Code's own matching has more rules.
    """
    return fnmatch.fnmatchcase(action, rule)


def report_lab5(lab) -> None:
    """Print the effective settings for the sample developer, and what happens to a few actions."""
    layers = {k: v for k, v in load_json("settings_layers.json").items() if not k.startswith("_")}
    settings = lab.effective_settings(layers)
    print(json.dumps(settings, indent=2))
    print()
    for action in LAB5_ACTIONS:
        print(f"  {lab.decision(settings, action):5}  {action}")


def unwritten_steps(lab, exc: Exception) -> list[int]:
    """The steps whose raise NotImplementedError line is still in the lab file."""
    import re

    try:
        text = Path(lab.__file__).read_text(encoding="utf-8")
    except (OSError, TypeError, AttributeError):
        text = ""
    todo = sorted({int(n) for n in re.findall(r'raise NotImplementedError\("STEP (\d+)', text)})
    if not todo:
        match = re.match(r"STEP (\d+)", str(exc))
        todo = [int(match.group(1))] if match else []
    return todo


def steps_phrase(todo: list[int]) -> str:
    if len(todo) > 1:
        return "Steps " + ", ".join(str(n) for n in todo[:-1]) + f" and {todo[-1]} aren't"
    return f"Step {todo[0]} isn't" if todo else "A step isn't"


def run_lab_file(lab, lab_id: str, report, *args) -> None:
    """Run a lab's report, or say plainly which step is still to do (no long traceback).

    Used by `python labN_*.py`. The checker, `python check.py labN`, shows the same thing step by step.
    """
    import sys
    import traceback

    try:
        report(lab, *args)
    except NotImplementedError as exc:
        print(f"Not ready yet: {steps_phrase(unwritten_steps(lab, exc))} written, so there's no result to show. "
              "That's normal while you work.")
        print(f"See how far you are and what to do next:  python check.py {lab_id}")
        sys.exit(1)
    except Exception as exc:  # a short, readable message instead of a long traceback
        own = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == getattr(lab, "__file__", "")]
        where = f" (line {own[-1].lineno}: {own[-1].line})" if own else ""
        print(f"Your code raised {type(exc).__name__}: {exc}{where}")
        print(f"The checker names the step and what to fix:  python check.py {lab_id}")
        sys.exit(1)
