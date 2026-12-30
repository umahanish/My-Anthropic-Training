# Anthropic Engineering, one page: all 22 articles as sketches

This page adds a second way to see the same 22 articles. The [README map](README.md) shows the course
workflow: which article belongs to which module and in what order. This gallery shows the articles
themselves: one small sketch per article, with what it shows and why a student should care, all on one
poster.

Nothing in the README or the cards has changed. The gallery sits beside them.

![All 22 Anthropic engineering articles as sketches, in six chapters](gallery/engineering-gallery.svg)

[Open the poster on its own](gallery/engineering-gallery.svg) for zooming, or use the
[PNG copy](gallery/engineering-gallery.png) (1592 × 2680) in slides.

## What it is for

| Purpose | Why it helps |
|---|---|
| **See the whole field at once** | Students meet these ideas one module at a time and rarely see how they connect. Six chapters, from how an agent is put together to how agents remember and work as teams, give them the big picture in one glance |
| **Remember the idea, not the article** | Each article is long. A sketch of boxes and arrows is what students recall in a design review or an interview, and it points them back to the full text |
| **Know why it matters** | Every tile has a "Why" line. It answers the question students always ask: "why do I need this for my own work?" |
| **Know what is already taught** | The green, amber and blue badges show what the course already covers, what it covers in part, and what has a new card. Trainers can see the gaps without reading the table |

## How to use it

| You are | Do this |
|---|---|
| A trainer, first day | Project the whole poster for two minutes as "where we are going". Point to one tile per chapter |
| A trainer, each module | Open the module with its tiles (the "Teach it from" column below), then teach from the card or the existing lab |
| A trainer, last day | Put the poster up again and ask each group to explain one chapter in two minutes, using only the sketches |
| A learner | Print it on A3 as a revision sheet. Cover the words under a sketch and say what the sketch means, then check |

## How the gallery differs from the map

| | [README map](README.md#the-map-where-each-article-sits-in-the-course) | This gallery |
|---|---|---|
| Answers | Where does this article sit in the course? | What does this article say, and why should I care? |
| Shape | A workflow by module, 4 to 10 | A poster in six chapters by topic |
| One tile shows | Number and short name | A sketch, the idea in one line, why it matters, status and module |
| Best for | Planning the programme | Teaching, revision and the first-day overview |

## All 22 tiles

### Chapter 1. Agent patterns: how an agent is put together

| # | Article (original) | What the sketch shows | Why students need it | Teach it from |
|---|---|---|---|---|
| 01 | [Building effective agents](https://www.anthropic.com/research/building-effective-agents) | Fixed workflows first; a free agent loop only when the path is unknown. | Stops students from building an agent where three prompts in a row would do. | Module 8, taught: [Agentic patterns cheat sheet](../Agentic%20Systems%20%26%20Workflow%20Architecture/Agentic_Patterns_Cheat_Sheet.md), [Module 8 concepts](../Agentic%20Systems%20%26%20Workflow%20Architecture/00_Start_Here_Agentic_Concepts.md) |
| 02 | [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) | A lead agent plans and hands searches to parallel subagents. | Shows when the extra tokens of a team pay off, and when they do not. | Module 8, partly taught: [Card 02](cards/02-multi-agent-research.md) |
| 03 | [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Everything shares one attention budget; keep only high-signal tokens. | Explains why long agents get worse, and what to cut, compact or move out. | Module 4, partly taught: [Card 03](cards/03-context-engineering.md) |
| 04 | [Contextual retrieval](https://www.anthropic.com/research/contextual-retrieval) | Add a line of context to each chunk, then search two ways and rerank. | A cheap fix that makes RAG find the right chunk much more often. | Module 5, taught: [Module 5 learner guide](../RAG/Claude_Course_Session5_Student_Lab_Guide_2026_Claude.md), Python Labs `lab05` |

### Chapter 2. Tools: what the agent can reach, and how cheaply

| # | Article (original) | What the sketch shows | Why students need it | Teach it from |
|---|---|---|---|---|
| 05 | [Writing effective tools for agents, with agents](https://www.anthropic.com/research/writing-tools-for-agents) | Design a tool for how an agent reads it, then improve it with evals. | Most agent failures start at a vague tool, not at the model. | Module 6, partly taught: [Card 05](cards/05-writing-agent-tools.md) |
| 06 | [Introducing advanced tool use](https://www.anthropic.com/research/advanced-tool-use) | Search for tools, call them from code, and teach them by example. | What to do when one agent has fifty tools instead of five. | Module 6, new: [Card 06](cards/06-advanced-tool-use.md) |
| 07 | [Code execution with MCP](https://www.anthropic.com/research/code-execution-with-mcp) | Servers become code files; the agent writes a script and gets one answer. | Keeps big data out of the context window and cuts tokens sharply. | Module 6, new: [Card 07](cards/07-code-execution-with-mcp.md) |
| 08 | [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) | Load a skill in three steps: name, instructions, then files only if needed. | Lets one agent hold many skills without filling its context. | Module 7, taught: [Module 7 learner guide](../Claude-code/Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md) Lab 5.1, [Module 2 guide](../Claude-Platform-Mastery/Claude_Course_Session2_Student_Lab_Guide_2026_Claude.md) Lab 3.3, [Module 9 labs](../Enterprise%20Integration%20%26%20Deployment/labs/README.md) skill review |

### Chapter 3. Harnesses: keeping long work on track and measured

| # | Article (original) | What the sketch shows | Why students need it | Teach it from |
|---|---|---|---|---|
| 09 | [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | Each session works like a new shift: read notes, do one thing, commit. | How an agent keeps going for days without losing the thread. | Module 8, new: [Card 09](cards/09-long-running-agents.md) |
| 10 | [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps) | A planner, a builder and a separate skeptical judge of the running app. | Agents grade their own work too kindly; a second agent fixes that. | Module 8, new: 17 in Lab C, then 14 and 15 to close the guardrails section |
| 11 | [Scaling Managed Agents](https://www.anthropic.com/research/managed-agents) | Brain, hands and session log as separate parts that fail on their own. | The shape of a hosted agent that can run overnight with no one watching. | Module 8, taught: [Module 8 learner guide](../Agentic%20Systems%20%26%20Workflow%20Architecture/Claude_Course_Session8_Student_Lab_Guide_2026_Claude.md) Lab 8 |
| 12 | [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Many tries per task, several kinds of grader, pass@k and pass^k. | Without evals, every prompt change is a guess. | Module 10, taught: [Module 10 concepts](../Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/00_Start_Here_Concepts.md), [Lab C evals](../Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/labs/evals/README.md) |

### Chapter 4. Safety: limits that hold even when the model is wrong

| # | Article (original) | What the sketch shows | Why students need it | Teach it from |
|---|---|---|---|---|
| 13 | [Beyond permission prompts: sandboxing Claude Code](https://www.anthropic.com/research/claude-code-sandboxing) | Two walls around the agent: one for files, one for the network. | Fewer approval prompts and more safety at the same time. | Module 10, taught: [Module 10 learner guide](../Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md) section 2 |
| 14 | [How we built Claude Code auto mode](https://www.anthropic.com/research/claude-code-auto-mode) | Safe actions pass by rule; the rest go to a fast filter, then a careful check. | A real design for letting an agent act without asking about everything. | Module 10, partly taught: [Card 14](cards/14-claude-code-auto-mode.md) |
| 15 | [How we contain Claude across products](https://www.anthropic.com/research/how-we-contain-claude) | Hard limits in the environment first; approvals and classifiers on top. | Checks that rely on odds will miss something; walls do not. | Module 10, new: [Card 15](cards/15-containing-claude.md) |
| 16 | [Confidential inference via trusted virtual machines](https://www.anthropic.com/research/confidential-inference-trusted-vms) | Prompts stay encrypted except inside one small, attested loader. | Answers the client question: who can see our prompts? | Module 9, new: [Card 16](cards/16-confidential-inference.md) |

### Chapter 5. At scale: what happens with thousands of agents

| # | Article (original) | What the sketch shows | Why students need it | Teach it from |
|---|---|---|---|---|
| 17 | [Quantifying infrastructure noise in agentic coding evals](https://www.anthropic.com/research/infrastructure-noise) | Same model, different container sizes, different scores. | Teaches students to read benchmark gaps with care. | Module 10, new: [Card 17](cards/17-infrastructure-noise.md) |
| 18 | [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/research/building-c-compiler) | Sixteen agents, no boss, one shared repo and lock files. | Shows that tests, not a manager, steer agents at scale. | Module 7, new: [Card 18](cards/18-parallel-claudes-c-compiler.md) |
| 19 | [Migrating our Messages API to Rust](https://www.anthropic.com/research/migrating-api-to-rust) | Replay live traffic through old and new code and compare fingerprints. | Writing the code was quick; proving it behaves the same was the job. | Module 9, new: [Card 19](cards/19-messages-api-to-rust.md) |
| 20 | [Redesigning source control at Anthropic](https://www.anthropic.com/research/redesigning-source-control) | Thin clients, regional caches and a server that does the heavy work. | What thousands of agent merges a day do to your platform. | Module 9, new: [Card 20](cards/20-redesigning-source-control.md) |

### Chapter 6. Memory and teams: added December 2026, remembering and working as an organisation

| # | Article (original) | What the sketch shows | Why students need it | Teach it from |
|---|---|---|---|---|
| 21 | [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory) | Memory in layers, and an offline pass that checks notes against the log. | A wrong note is trusted forever unless something checks it. | Module 8, new: [Card 21](cards/21-agent-memory-and-dreaming.md) |
| 22 | [Evidence from scaling agents at Anthropic](https://www.anthropic.com/institute/scaling-agents) | Tens of thousands of agents in teams, with identity, sandboxes and checks. | Real evidence of what breaks when every engineer runs ten agents. | Module 9, new: [Card 22](cards/22-scaling-agents-at-anthropic.md) |

## How the poster was made

The poster is drawn by [`tools/build_gallery.py`](tools/build_gallery.py), a short Python script with no
dependencies. Each sketch is built from plain boxes, arrows and words, so every drawing is our own and
none is copied from Anthropic or from other posters about these articles. The words are our summaries;
the original articles are linked above.

To change a tile, edit its line in `TILES` (or its sketch in `sketch()`), then run, inside this folder:

```bash
python tools/build_gallery.py
```

To make a new PNG for slides, open the SVG in a browser and take a screenshot at 1592 × 2680, or use
any headless browser. `python run_all_checks.py` checks that the poster has all 22 tiles and matches the
script.
