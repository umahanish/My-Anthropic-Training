"""Lab 6.2, Path B (optional): run Claude Code's agent loop from your own Python code
with the Claude Agent SDK.

    python -m pip install claude-agent-sdk
    python sdk_demo.py --dry-run                       # shows the options, no API call
    python sdk_demo.py --lab ~/sdk-lab                 # real run, needs ANTHROPIC_API_KEY

The SDK signs in with an API key (Claude Console, billed per use); a Claude Pro plan
doesn't cover it. On a Pro plan, use headless_demo.py (Path A) instead.
The SDK reads ANTHROPIC_API_KEY from the environment. It does not load .env files.
Set the key only in the terminal you run this from: in a terminal where it is set,
the claude command bills the API too. --max-turns and --budget keep a run small.
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

PROMPT = ("Review contract_alerts.py for bugs that would give wrong results. "
          "Fix any you find, run python -m pytest -q, and show the output.")


def build_options(lab: Path, max_turns: int, budget: float):
    from claude_agent_sdk import ClaudeAgentOptions

    return ClaudeAgentOptions(
        cwd=str(lab),
        allowed_tools=["Read", "Edit", "Glob", "Grep", "Bash"],
        permission_mode="acceptEdits",   # file edits are approved without asking
        max_turns=max_turns,
        max_budget_usd=budget,
    )


def describe(message) -> str | None:
    from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, ToolUseBlock

    if isinstance(message, ResultMessage):
        return f"Done: {message.subtype}, turns={message.num_turns}, cost=${message.total_cost_usd or 0:.4f}"
    if not isinstance(message, AssistantMessage):
        return None
    parts = []
    for block in message.content:
        if isinstance(block, TextBlock):
            parts.append(block.text)
        elif isinstance(block, ToolUseBlock):
            parts.append(f"[tool] {block.name}")
    return "\n".join(parts) or None


async def run(options) -> None:
    from claude_agent_sdk import query

    async for message in query(prompt=PROMPT, options=options):
        line = describe(message)
        if line:
            print(line)


def main() -> None:
    parser = argparse.ArgumentParser(description="Claude Agent SDK demo for Module 7.")
    parser.add_argument("--lab", type=Path, default=Path.home() / "claude-code-lab")
    parser.add_argument("--max-turns", type=int, default=15)
    parser.add_argument("--budget", type=float, default=0.50, help="stop after this many US dollars")
    parser.add_argument("--dry-run", action="store_true", help="print the options and stop")
    args = parser.parse_args()

    options = build_options(args.lab.expanduser().resolve(), args.max_turns, args.budget)
    if args.dry_run:
        print(f"prompt: {PROMPT}")
        for field in ("cwd", "allowed_tools", "permission_mode", "max_turns", "max_budget_usd"):
            print(f"{field}: {getattr(options, field)}")
        return
    asyncio.run(run(options))


if __name__ == "__main__":
    main()
