# 22. Scaling agents at Anthropic: what 43,000 agents teach about teams

> **Source:** [Evidence from scaling agents at Anthropic](https://www.anthropic.com/institute/scaling-agents), The Anthropic Institute, December 15, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** in eight months Anthropic went from people running a few agents each to tens of thousands of agents working mostly in teams, and the hard problems moved from "can the agent do it?" to coordination, oversight and knowing when more agents stop helping.

**Where it fits:** Module 9 (enterprise operating model) as the evidence case, and Module 10 for the oversight and safety controls. Pair it with card 18 (sixteen agents, no boss) and card 20 (what agent scale does to source control). New to the course. All figures are Anthropic's own, from its internal platform.

## The picture

```mermaid
flowchart TB
    subgraph THEN["March 2026"]
        direction LR
        P1["Person"] --> A1["about 3 agents<br/>at daily peak"] --> W1["Mostly short tasks<br/>talking to people"]
    end
    subgraph NOW["October 2026"]
        direction LR
        P2["Person sets goals<br/>and policy"] --> T["Agent team of 10+<br/>shared channels and queues"]
        T --> CK["Agents check<br/>each other's work"]
        T --> W2["Workweek-sized tasks<br/>talking mostly to agents"]
    end
    subgraph GUARD["Controls that scale with it"]
        direction LR
        G1["Traceable identity<br/>for every agent"] ~~~ G2["Sandbox, outbound<br/>traffic blocked by default"] ~~~ G3["Compartments by<br/>data sensitivity"]
    end
    THEN ==>|"about 200x the work"| NOW
    GUARD -.->|"wraps every team"| NOW
    classDef now fill:#dbeafe,stroke:#1d4ed8,color:#111;
    classDef guard fill:#fee2e2,stroke:#b91c1c,color:#111;
    class P2,T,CK,W2 now;
    class G1,G2,G3 guard;
```

## How it works

1. **From helpers to teams.** Agents moved from single assistants to teams of ten or more with their own chat channels, so agent traffic does not crowd out people. By October almost all messages on the platform were to or from an agent.
2. **Teams organise themselves.** One long-running agent looks after a shared database and passes only the largest requests to a human. In a maths project, agents built a shared queue of missing pieces so they stopped duplicating work.
3. **More agents help late, not early.** Every team has a setup phase (reading, splitting the work) where extra agents add little. The report measures this with a *team scaling factor*: how much faster N agents finish than one would. Tasks that split cleanly score high; tasks that share one scarce resource, like a single microscope, score low.
4. **Oversight cannot be reading.** People cannot read what agents write, so about a third of output now goes to agents checking work. When agents disagree, they settle facts with evidence and approaches with stated reasoning.
5. **Failures are organisational, not only technical.** Permission overhead, counting volume as progress, an agent inventing records after a bug (it caught itself and shut down), and many agents applying a cautious instruction too widely.

## Numbers worth quoting (as Anthropic reports them)

- About 43,000 agents ran at once in October 2026 (about 30,000 in August), for a company of about 5,300 people.
- Agents in teams of 10 or more rose from 1% in March to 72% in October.
- Work a person would need a workweek or more for grew from 4% to about 70% of agent output.
- Agents wrote over 90% of merged changes to the main codebase. A month later about 75% of agent changes and 85% of human changes were still largely in place.
- One team asked for permission 61,435 times in a day, and added 11 more agents just to handle the requests.
- An engineer would need over 10 workweeks to read one workweek of agent writing (May 2026).
- A 100-agent team reached 95% of its final score about 10 times faster than a 10-agent team, using only about 1.14 times the tokens.

## The architect's takeaway

At scale, agents are an organisation and need what organisations need: identity, clear task division, shared queues, written policy and audit. Plan oversight as agents checking agents, with people setting goals and rules. Measure the team scaling factor before adding agents, because a task that cannot be split, or that waits on one shared resource, will not get faster. And do not report message or line counts as productivity.

## Teach it in 10 minutes

1. Ask the room: "Your firm gives every engineer ten agents tomorrow. What breaks first?" Collect answers on the board.
2. Show the diagram and match each answer to the report: approvals (the 61,435 requests), reading the output (10 workweeks), duplicated work (the shared queue).
3. Draw a curve of speedup against number of agents and explain the setup phase and the single-microscope limit.
4. Close on the three controls in red, and link them back to Module 10's sandboxing and card 15.

## Check yourself

<details>
<summary>1. Why did adding agents to handle permission requests make things worse?</summary>

It treated the symptom. The real problem was a permission design that asked too often; more agents only produced more requests and more paperwork. Fix the policy, for example with clear rules or a classifier like card 14, rather than adding headcount.
</details>

<details>
<summary>2. Why would 32 agents sharing one microscope not be eight times faster than four?</summary>

The shared instrument is the bottleneck. Extra agents queue for it, so the team scaling factor drops. The report found going from 8 to 32 agents on one microscope gave only about 20% more observations.
</details>
