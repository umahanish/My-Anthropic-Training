"""Block any prompt or tool call that carries a GitHub token or an Anthropic key.

Claude Code's version of the LangChain blog's PIIMiddleware(..., strategy="block").
Registered twice in .claude/settings.json:
  UserPromptSubmit  -> your prompt is stopped before it reaches the model
  PreToolUse        -> a Bash command, a file write or an MCP call is stopped before it runs
Exit code 2 blocks; the stderr text says why. Exit 0 lets it through.
"""
import json
import re
import sys

# Same pattern as token_patterns.COURSE_PATTERN (Lesson 7.9b). Keep the two in step.
TOKEN = re.compile(
    r"\b(?:"
    r"gh[pousr]_[A-Za-z0-9]{36,}"        # classic PAT (ghp_), OAuth (gho_), app user (ghu_), app server (ghs_), refresh (ghr_)
    r"|github_pat_[A-Za-z0-9_]{40,}"     # fine-grained personal access token
    r"|sk-ant-[A-Za-z0-9_-]{20,}"        # Anthropic API key or a claude setup-token token
    r")"
)

event = json.load(sys.stdin)
text = event.get("prompt", "") + " " + json.dumps(event.get("tool_input", {}))

if TOKEN.search(text):
    where = "your prompt" if "prompt" in event else f"the {event.get('tool_name', 'tool')} call"
    print(f"Blocked: {where} contains something shaped like a secret token. "
          "Never paste tokens into Claude Code. Use `gh auth login` or an environment variable, "
          "and revoke the token if it was real.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
