"""STARTER: block any prompt or tool call that carries a GitHub token or an Anthropic key.

Claude Code's version of the LangChain blog's PIIMiddleware(..., strategy="block").
Registered twice in .claude/settings.json:
  UserPromptSubmit  -> your prompt is stopped before it reaches the model
  PreToolUse        -> a Bash command, a file write or an MCP call is stopped before it runs
Exit code 2 blocks; the stderr text says why. Exit 0 lets it through.
"""
import json
import re
import sys

# TODO (Lab Step 4): this is the LangChain blog's pattern. It only catches classic
# tokens. Extend it until `python check_lab.py` passes Step 4. Run
# `python token_patterns.py` in the lesson folder to see what it misses.
TOKEN = re.compile(r"ghp_[A-Za-z0-9]{36}")

event = json.load(sys.stdin)
text = event.get("prompt", "") + " " + json.dumps(event.get("tool_input", {}))

if TOKEN.search(text):
    where = "your prompt" if "prompt" in event else f"the {event.get('tool_name', 'tool')} call"
    print(f"Blocked: {where} contains something shaped like a secret token. "
          "Never paste tokens into Claude Code. Use `gh auth login` or an environment variable, "
          "and revoke the token if it was real.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
