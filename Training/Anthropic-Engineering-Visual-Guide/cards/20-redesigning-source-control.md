# 20. Redesigning source control for agent-scale work

> **Source:** [Redesigning source control at Anthropic](https://www.anthropic.com/research/redesigning-source-control), Anthropic Engineering, October 13, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** when agents and CI push tens of thousands of merges a day, git's offline-first design stops fitting, so Anthropic built a server-centred system (Scion) where clients stay thin and fetch only what they need.

**Where it fits:** Module 9 or the Module 10 operating-model workshop, as "what agent scale does to your platform". New to the course.

## The picture

```mermaid
flowchart LR
    subgraph Clients["Thin, always-online clients"]
        DEV["Engineer"]
        AG["Agents"]
        CI["CI jobs"]
    end
    Clients -->|"scn: ask for only the trees and files needed"| D["Daemon on each machine"]
    D --> RC["Regional cache<br/>over 99% hit rate"]
    subgraph SRV["Authoritative servers"]
        WAL["Changesets in a write-ahead log<br/>changed files vs first parent"]
        BLOB["Content-addressed blobs"]
        DER["Derived data<br/>blame, history, graph indexes"]
    end
    RC --> SRV
    WAL --> DER
```

## How it works

1. **The pressure:** merges grew from about 2,500 a day in May 2026 to over 30,000 a day by September, and hundreds of git mirrors were hard to run.
2. **Server does the work.** History, blame, commits and merges happen on the server. Many jobs read code through APIs and never need a local copy.
3. **Changesets, not full trees.** Each change records only the files that differ from its first parent, pointing at stored file contents. Nothing ever holds a full copy of the repo.
4. **Derived data on demand.** Blame and history are computed from changesets by one general mechanism, early or lazily, and can change without updating clients.
5. **Tiers isolate failures:** machine daemon, regional cache, authoritative servers.
6. **Agents built much of it.** Engineers set the architecture and said "no" when Claude over-built; reviews checked the intent of a change rather than every line.

## Numbers worth quoting (as Anthropic reports them)

- The migration took five months with a team of seven.
- Scion's CPU and memory footprint is about 200 times smaller than the old git mirror setup; CI and research checkouts went from minutes to seconds; CI gained 25% CPU capacity.
- A Claude-written rewrite of the ingestion pipeline used 20 times less memory and ran 4 times faster.

Anthropic says Scion is not a general replacement for git; it shares the ideas so others can adopt parts of them.

## The architect's takeaway

Agents change the load profile of every developer platform: more commits, more checkouts, more CI, all the time. Before rolling out coding agents widely, check whether merge queues, CI capacity and repository hosting are sized for machine-speed contributors, not human-speed ones.

## Teach it in 10 minutes

1. Ask how many merges a day their team does. Multiply by 10 for an agent rollout and ask what breaks first.
2. Draw the diagram and compare it with git: where does the full repo live in each?
3. Point out the merge-queue change: Anthropic moved to testing after merge and before deploy. Ask whether their release process could do the same.

## Check yourself

<details>
<summary>1. Why does an always-online design suit agents better than git's offline design?</summary>

Agents and CI are always connected and start fresh often. Fetching only what is needed from a server is faster and cheaper than cloning and maintaining a full local repo each time.
</details>

<details>
<summary>2. What did engineers spend their time on, if Claude wrote much of the code?</summary>

Architecture, design trade-offs and saying no to over-built or constraint-breaking changes, plus reviewing the intent of each change.
</details>
