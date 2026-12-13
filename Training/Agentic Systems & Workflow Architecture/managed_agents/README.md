# Lab 8: the same agent, hosted by Anthropic (Claude Managed Agents)

In Labs 1 to 7 **your code** ran the loop. Here Anthropic runs the loop **and** the computer the tools run on.
You describe the agent once, then start a session for each job.

```mermaid
flowchart LR
    subgraph You["Your code (a few lines)"]
        A[run_session.py]
    end
    subgraph Anthropic["Hosted by Anthropic"]
        B["Agent<br/>model + system prompt + tools<br/>(the brain's settings)"]
        S[("Session<br/>append-only event log")]
        E["Environment<br/>cloud container: bash, files<br/>(the hands)"]
    end
    A -- "create once" --> B
    A -- "create once" --> E
    A -- "create per run" --> S
    A -- "user.message event" --> S
    S -- "agent.message, agent.tool_use,<br/>session.status_idle" --> A
    B <--> S
    S <--> E
```

| Object | What it is | How often |
|---|---|---|
| Agent | model, system prompt, tools | create once, reuse (it is versioned) |
| Environment | the sandbox: a cloud container, its network rules | create once, reuse |
| Session | one run; an event log that outlives your script | every run |
| Events | you send `user.message`; you read `agent.message`, `agent.tool_use`, `session.status_idle` | many per session |

## Before you start

- This lab **costs money**: tokens plus session run time. There is no offline mock. If you have no key, do the dry run
  and read the code with your trainer.
- Managed Agents is in beta. The SDK adds the beta header (`managed-agents-2026-04-01`) for you.
- Sign in with `ant auth login` (opens a browser), or set `ANTHROPIC_API_KEY`.
- On Windows, the `ant` CLI runs inside WSL, not PowerShell. The Python script works in PowerShell.

## Steps

```bash
# 0. No key? See every request without sending anything
python run_session.py --dry-run

# 1. Create the agent and the environment once (prints both IDs, records them in claude-lock.json)
ant apply agents/contract-analyst.md environments/contract-sandbox.yaml

# 2. Start a session and stream it
AGENT_ID=agent_...  ENVIRONMENT_ID=env_...  python run_session.py
#    (PowerShell: $env:AGENT_ID="agent_..."; $env:ENVIRONMENT_ID="env_..."; python run_session.py)
#    No ant CLI? `python run_session.py --create` makes both through the Python SDK and prints their IDs.
```

The same with the CLI only (a session needs an environment, and the message is sent as an event):

```bash
ant beta:sessions create --agent "$AGENT_ID" --environment-id "$ENVIRONMENT_ID" --title "Renewal report"
ant beta:sessions:events send --session-id "$SESSION_ID" <<YAML
events:
  - type: user.message
    content:
      - type: text
        text: Produce the renewal report for these contracts. (paste the CSV from run_session.py --dry-run)
YAML
```

Reading the streamed reply takes more logic than one shell command, which is why the lab uses `run_session.py`.

## Expected result

The stream shows `[sandbox tool: bash]` or file tools while the agent writes the CSV and calculates the dates in
Python, then a table like this (same answer key as Labs 1 to 7, with today fixed at 2026-08-01):

| Vendor | Deadline | Days left | Risk |
|---|---|---|---|
| Nimbus Cloud Services | 2026-08-26 | 25 | HIGH |
| BrightPath Security Solutions | 2026-08-26 | 25 | HIGH |
| Vertex Networking Group | 2026-09-06 | 36 | MEDIUM |
| Alderwood Office Supplies | 2026-10-16 | 76 | LOW |
| Fixed-Term Consulting LLC | n/a | n/a | LOW |

**Checkpoint:** the table matches, and you can say which line of `run_session.py` would have to change to run a
second job tomorrow (only the session and the event: the agent and the environment are reused).

## Discuss

1. Which of Labs 1 to 7 would you move here, and which would you keep in your own code? (Hint: Lab 7's approval
   gate needs a person in the loop. With Managed Agents that step goes in a custom tool that your own code answers;
   see "Custom tools" in the Tools docs.)
2. The environment allows no internet. What would you change to let the agent read a contract from your
   document store, and what would you lock down?
3. Why can't a hosted agent reach an MCP server on `localhost`? (It runs in Anthropic's cloud, not on your laptop.
   Give it a URL it can reach, or keep that part in your own loop.)

## Read more

- Managed Agents overview and quickstart: <https://platform.claude.com/docs/en/managed-agents/overview>
- Engineering post, "Scaling Managed Agents: Decoupling the brain from the hands": <https://www.anthropic.com/engineering/managed-agents>
