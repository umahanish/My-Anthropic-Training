"""Allow at most five pushes in one Claude Code session.

Claude Code's version of the LangChain blog's
    ToolCallLimitMiddleware(tool_name="github__push_files", run_limit=5)
Registered as a PreToolUse hook for Bash (git push) and the GitHub MCP push tool.
The count is kept per session in your temp folder, so a new session starts at zero.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

MAX_PUSHES = 5
PUSH = re.compile(r"\bgit\s+push\b")

event = json.load(sys.stdin)
tool = event.get("tool_name", "")
command = event.get("tool_input", {}).get("command", "")
if not (PUSH.search(command) or tool == "mcp__github__push_files"):
    sys.exit(0)

session = re.sub(r"[^A-Za-z0-9-]", "", event.get("session_id", "")) or "unknown"
counter = Path(tempfile.gettempdir()) / "claude-push-limit" / f"{session}.count"
counter.parent.mkdir(parents=True, exist_ok=True)
pushes = int(counter.read_text()) if counter.exists() else 0

if pushes >= MAX_PUSHES:
    print(f"Blocked: this session has already pushed {MAX_PUSHES} times. "
          "Stop and ask the person what to do next.", file=sys.stderr)
    sys.exit(2)
counter.write_text(str(pushes + 1))
sys.exit(0)
