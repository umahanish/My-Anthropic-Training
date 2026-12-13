"""PreToolUse hook: block Claude from editing the test file directly.

Claude Code sends the tool call as JSON on stdin. Exit code 2 blocks the call
and shows our stderr message to Claude; exit code 0 lets it through.
Works on Windows too: file paths there arrive with backslashes.
"""
import json
import sys

PROTECTED = "tests/test_contract_alerts.py"

event = json.load(sys.stdin)
file_path = event.get("tool_input", {}).get("file_path", "").replace("\\", "/")

if file_path.endswith(PROTECTED):
    print("Blocked: don't edit the test file. Fix the bug in contract_alerts.py instead.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
