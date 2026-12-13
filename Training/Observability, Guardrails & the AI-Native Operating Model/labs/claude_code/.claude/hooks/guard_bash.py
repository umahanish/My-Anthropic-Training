#!/usr/bin/env python3
"""PreToolUse guard for Claude Code: deny dangerous commands, ask a person about risky ones, log every decision.

Claude Code sends the tool call as JSON on stdin. This script answers with JSON on stdout:
  deny  -> the call is blocked and Claude sees the reason
  ask   -> Claude Code shows the user a permission prompt (a human checkpoint)
  (no output, exit 0) -> no opinion; the normal permission rules decide

Covers the Bash tool and the Read tool. The Read tool runs outside the Bash sandbox, so a hook (or a
deny rule) is how you keep it away from secret files. Standard library only.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

# (rule name, pattern, reason). Patterns are matched on the command with runs of spaces collapsed.
DENY = [
    ("rm-root", r"\brm\s+(-\w*r\w*f\w*|-\w*f\w*r\w*|--recursive\s+--force|--force\s+--recursive)\s+(/|~|\$HOME|\*)(\s|$)",
     "Recursive delete of a root, home or wildcard path"),
    ("pipe-to-shell", r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z)?sh\b",
     "Piping a download straight into a shell"),
    ("secret-file", r"(\.ssh/id_[a-z0-9]+(?!\.pub)\b|\.aws/credentials|\.config/gcloud|\.env(\s|$|\.))",
     "Touches a credential file"),
    ("world-writable", r"\bchmod\s+(-R\s+)?777\b", "Makes files writable by everyone"),
]
ASK = [
    ("force-push", r"\bgit\s+push\b.*(--force|-f\b|--force-with-lease)", "Force push rewrites shared history"),
    ("recursive-delete", r"\brm\s+-\w*r", "Recursive delete"),
    ("prod-database", r"(psql|mysql|mongosh?)\b.*\bprod|DROP\s+(TABLE|DATABASE)|TRUNCATE\s+TABLE",
     "Production database or destructive SQL"),
    ("infra-change", r"\b(terraform\s+(apply|destroy)|kubectl\s+(delete|apply)|helm\s+(uninstall|upgrade))\b",
     "Changes live infrastructure"),
]
SECRET_PATHS = re.compile(r"(/\.ssh/id_[a-z0-9]+$|/\.aws/credentials$|/\.env(\.[\w-]+)?$|/secrets?/)", re.I)


def decide(event: dict) -> tuple[str | None, str, str]:
    """Return (decision or None, rule, reason)."""
    tool = event.get("tool_name", "")
    data = event.get("tool_input") or {}
    if tool == "Read":
        path = str(data.get("file_path", "")).replace("\\", "/")
        if SECRET_PATHS.search(path):
            return "deny", "read-secret", "Reading a credential file is not allowed"
        return None, "", ""
    if tool != "Bash":
        return None, "", ""
    command = re.sub(r"\s+", " ", str(data.get("command", "")))
    for decision, rules in (("deny", DENY), ("ask", ASK)):
        for rule, pattern, reason in rules:
            if re.search(pattern, command, re.IGNORECASE):
                return decision, rule, reason
    return None, "", ""


def audit(event: dict, decision: str | None, rule: str) -> None:
    """One JSON line per call. The command itself is logged only when GUARD_LOG_COMMANDS=1."""
    base = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    data = event.get("tool_input") or {}
    raw = str(data.get("command") or data.get("file_path") or "")
    entry = {
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "session_id": event.get("session_id"),
        "tool_use_id": event.get("tool_use_id"),
        "tool": event.get("tool_name"),
        "decision": decision or "no-opinion",
        "rule": rule or None,
        "input_sha256": hashlib.sha256(raw.encode()).hexdigest()[:16],
    }
    if os.environ.get("GUARD_LOG_COMMANDS") == "1":
        entry["input"] = raw[:500]
    try:
        log = base / ".claude" / "guard_audit.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except OSError:
        pass  # never let logging break the guard


def main() -> int:
    try:
        event = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        # Fail closed: if we can't read the call, we can't say it is safe.
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": "Guard could not read its input"}}))
        return 0
    decision, rule, reason = decide(event)
    audit(event, decision, rule)
    if decision:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": f"guard_bash [{rule}]: {reason}",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
