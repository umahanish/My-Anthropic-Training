# 21. Agent memory in layers, and "dreaming" to keep it true

> **Source:** [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory), Anthropic Engineering, November 6, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** an agent's memory works best as layers, from the raw transcript up to a small set of notes loaded every session, plus an offline "dreaming" pass that checks notes against the transcript, fixes the wrong ones and builds a linked wiki.

**Where it fits:** Module 8, after card 09 (long-running harnesses). Card 09 hands work between sessions with a progress file; this card asks what the agent should remember across many sessions and how to stop that memory going stale. New to the course. Card 03 (context engineering) explains why the top layer must stay small.

## The picture

```mermaid
flowchart TB
    subgraph LIVE["During a session"]
        direction TB
        L4["4. Loaded every session<br/>a short index, kept small"]
        L3["3. Wiki<br/>linked pages built from notes"]
        L2["2. Notes<br/>written by the agent as it works"]
        L1["1. Transcripts<br/>searchable log of what happened"]
        L4 -->|"link to detail"| L3
        L3 -->|"link to evidence"| L2
        L2 -.->|"search when unsure"| L1
    end
    subgraph DREAM["Offline: dreaming"]
        direction TB
        D1["Check notes against transcripts"]
        D2["Fix or delete wrong notes"]
        D3["Add, merge and prune wiki pages"]
        D4["Promote the few facts every session needs"]
        D1 --> D2 --> D3 --> D4
    end
    L1 ==>|"ground truth"| D1
    D2 ==> L2
    D3 ==> L3
    D4 ==> L4
    classDef top fill:#dbeafe,stroke:#1d4ed8,color:#111;
    classDef dream fill:#fef3c7,stroke:#b45309,color:#111;
    class L4 top;
    class D1,D2,D3,D4 dream;
```

## How it works

1. **What counts as memory.** Knowledge the agent gains from its own work that survives between sessions as readable text. It is not a change to model weights, not what the model holds inside one conversation, and not compaction.
2. **Four layers.** Transcripts at the bottom are the record of what really happened. Notes are what the agent chose to write down. A wiki organises notes into linked pages. A small top layer is loaded into every session, and points down to the rest.
3. **The hard part is choosing.** The agent must decide what to save before it knows what will matter. Notes written in the moment can be wrong, and a wrong note gets trusted in every later session.
4. **Dreaming fixes that offline.** A separate pass reads the transcripts, corrects notes that disagree with them, builds and prunes the wiki, repairs broken links, and moves only the facts every session needs into the top layer. Anthropic compares it to how sleep consolidates memory.
5. **Steering matters less for strong models.** Giving the agent a purpose for memory works better than strict rules on what to save. Weaker models need plainer instructions, such as "read memory first" and "test your theory before you write it down".

## Numbers worth quoting (as Anthropic reports them)

- On a large internal code corpus (about 350,000 files), the wiki alone answered 13% of graded criteria after 2 dreaming sessions and 48% after 128. Wiki plus search reached 61%, against 53% for search alone, and saved about 20,000 tokens per question.
- In a game test, one wrong note put a building on the wrong side of a map. After dreaming corrected it against the transcript, the agent reached its goal at action 1,935. The run with the wrong note, and the run with no memory, did not get there within 3,000 actions.
- An older model (Sonnet 4.6) barely improved with memory alone (0.330 to 0.364 on a database task), but reached 0.641 when told to read memory first and test its theories.
- When several agents wrote to one shared table, 41 of 57 facts survived (72%). With one page per contract and terms quoted word for word, all 57 survived.
- Claude Code's auto memory loads only the first 200 lines or 25 KB of `MEMORY.md` at the start of a session.

## The architect's takeaway

Treat agent memory like a data platform, not a notepad: an immutable log at the bottom, curated layers above it, and a batch job that reconciles them. Keep the always-loaded layer small and make it an index. Give parallel writers their own files. Budget for the cost of dreaming, and for wikis that grow larger than their sources if nobody prunes them.

## Teach it in 10 minutes

1. Ask: "What do you keep in your head, in a notebook, in a team wiki and in email archives?" Map each answer to a layer.
2. Draw the four layers, then the dreaming loop beside them. Point out that only the transcript is ground truth.
3. Tell the wrong-note story from the game test and ask how students would have caught it. (Check the note against what actually happened.)
4. Show this course's own example: the `MEMORY.md` index that Claude Code loads, and why it has a line limit.

## Check yourself

<details>
<summary>1. Why are transcripts at the bottom of the stack, and never edited by dreaming?</summary>

They are the record of what actually happened, so they are the ground truth that every note and wiki page is checked against. If dreaming could rewrite them, there would be nothing left to check against.
</details>

<details>
<summary>2. Why keep the top layer small instead of loading the whole wiki every session?</summary>

Everything loaded shares the context budget (card 03). A short index that links to detail keeps the session focused and loads deeper pages only when they are needed.
</details>
