"""Run the Contract Analyst on Claude Managed Agents (beta): Anthropic hosts the loop and the sandbox.

Four objects (the "brain, hands and session" idea):
    Agent        the brain's settings: model, system prompt, tools        -> create ONCE, reuse
    Environment  the hands: a cloud container where bash and files run    -> create ONCE, reuse
    Session      one run: an append-only event log you can reconnect to   -> create EVERY run
    Events       what you send (user.message) and what streams back (agent.message, session.status_idle)

Steps
    1. Sign in:   ant auth login        (or set ANTHROPIC_API_KEY)
    2. Create:    ant apply agents/contract-analyst.md environments/contract-sandbox.yaml
                  (prints both IDs and records them in claude-lock.json)
                  or run this script with --create to make them through the Python SDK instead
    3. Run:       AGENT_ID=agent_... ENVIRONMENT_ID=env_... python run_session.py
    No key yet?   python run_session.py --dry-run     # prints what would be sent, calls nothing

This costs money (tokens plus session run time). There is no offline mock for it.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "labs"))
from contracts_data import CONTRACTS  # noqa: E402  (the same five contracts as the labs)

MODEL = "claude-sonnet-5-5"
TOOLS = [{"type": "agent_toolset_20260401",
          "configs": [{"name": "web_search", "enabled": False}, {"name": "web_fetch", "enabled": False}]}]
ENV_CONFIG = {"type": "cloud", "networking": {"type": "limited", "allow_package_managers": False}}


def system_prompt() -> str:
    """The body of agents/contract-analyst.md (everything after the front matter)."""
    return (HERE / "agents" / "contract-analyst.md").read_text(encoding="utf-8").split("---", 2)[2].strip()


def task_text() -> str:
    rows = "\n".join(f"{c['vendor']},{c['ref']},{c['end']},{c['notice_days']},{'yes' if c['auto_renews'] else 'no'}"
                     for c in CONTRACTS)
    return ("Today is 2026-08-01. Here are our contracts as CSV "
            f"(vendor,ref,end_date,notice_days,auto_renews):\n{rows}\nProduce the renewal report.")


def user_event() -> dict:
    return {"type": "user.message", "content": [{"type": "text", "text": task_text()}]}


def dry_run() -> None:
    print("DRY RUN: nothing is sent.\n")
    print("1. Agent (create once):", json.dumps({"name": "Contract Analyst", "model": MODEL, "tools": TOOLS}, indent=1))
    print("   system prompt:", system_prompt()[:90] + "...")
    print("\n2. Environment (create once):", json.dumps({"name": "contract-sandbox", "config": ENV_CONFIG}, indent=1))
    print("\n3. Session (every run): agent=$AGENT_ID, environment_id=$ENVIRONMENT_ID")
    print("\n4. Event sent after the stream opens:", json.dumps(user_event(), indent=1)[:400], "...")
    print("\n5. Read the stream until session.status_idle.")
    print("\nCHECKPOINT dry run printed 5 steps")


def get_ids(client) -> tuple[str, str]:
    agent_id, env_id = os.getenv("AGENT_ID"), os.getenv("ENVIRONMENT_ID")
    if agent_id and env_id:
        return agent_id, env_id
    if "--create" not in sys.argv:
        sys.exit("Set AGENT_ID and ENVIRONMENT_ID (from `ant apply`), or pass --create. See the steps at the top.")
    agent = client.beta.agents.create(name="Contract Analyst", model=MODEL, system=system_prompt(), tools=TOOLS)
    env = client.beta.environments.create(name="contract-sandbox", config=ENV_CONFIG)
    print(f"Created. Reuse these next time instead of --create:\n  AGENT_ID={agent.id}\n  ENVIRONMENT_ID={env.id}\n")
    return agent.id, env.id


def main() -> None:
    if "--dry-run" in sys.argv:
        dry_run()
        return
    from anthropic import Anthropic
    client = Anthropic()  # uses `ant auth login` or ANTHROPIC_API_KEY
    agent_id, env_id = get_ids(client)
    session = client.beta.sessions.create(agent=agent_id, environment_id=env_id, title="Renewal report")
    print(f"Session {session.id} (its event log stays on the server, so you can read it again later)\n")
    with client.beta.sessions.events.stream(session.id) as stream:
        client.beta.sessions.events.send(session.id, events=[user_event()])  # send after the stream is open
        for event in stream:
            if event.type == "agent.message":
                print("".join(b.text for b in event.content if b.type == "text"), end="", flush=True)
            elif event.type == "agent.tool_use":
                print(f"\n[sandbox tool: {event.name}]")
            elif event.type == "session.status_idle":
                print("\n\nSession idle: the agent has finished this turn.")
                break


if __name__ == "__main__":
    main()
