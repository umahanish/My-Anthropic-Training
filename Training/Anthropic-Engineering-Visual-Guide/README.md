# Anthropic Engineering, visual guide: 22 articles mapped to this course

Anthropic's engineering team publishes long, free write-ups of how they build agents, tools, evals and
the infrastructure behind Claude. This folder turns 22 of them into a one-page map and short visual
cards that fit the ten modules of this programme.

- **Six of the 22 are already taught** in the modules. The table below links to the exact file.
- **Four are partly taught.** Each has a card that adds the missing part.
- **Twelve are new to the course.** Each has a card.

Every card has the same shape: one line, a diagram, how it works, numbers worth quoting, the
architect's takeaway, a 10-minute teaching plan and two check questions with answers. Every card links
to the original article. The diagrams and text are our own summaries, written for this course; read the
original for detail and quote numbers from it.

Articles 01 to 20 were checked on anthropic.com on December 18, 2026, and articles 21 and 22 on December 26, 2026.
Article 22 is a report from the Anthropic Institute rather than the engineering blog; it is here because it is the
best evidence so far of what running agents at company scale looks like.

**One-page gallery:** [gallery.md](gallery.md) shows all 22 articles as one poster of small sketches, each
with what it shows, why students need it and where the course teaches it. Use it for the first-day
overview, as a module opener or as a printed revision sheet. The map below stays the guide to the course
workflow.

## How to use it

| You are | Do this |
|---|---|
| A trainer | Open each module with the card for that module (10 minutes, plan on the card). The map below shows which cards belong where |
| Opening a module or the programme | Project the [one-page gallery](gallery.md) and point to that module's tiles |
| A learner | Read the card before the session, then the original article after it. Answer the two check questions without looking |
| Short of time | Teach the "Four big ideas" diagram below in one 20-minute slot at the end of the programme |

The diagrams use Mermaid, which GitHub draws directly. To project one, open the card on GitHub, or paste
the diagram into [mermaid.live](https://mermaid.live) and export it as an image.

## The map: where each article sits in the course

Read it from the top (Module 4) down (Module 10). Green: already taught. Amber: partly taught, card adds the rest. Blue: new card.

```mermaid
flowchart LR
    subgraph M10["Module 10 · Guardrails and evals"]
        direction TB
        A12["12 Demystifying evals"]
        A17["17 Infrastructure noise in evals"]
        A13["13 Sandboxing"]
        A14["14 Auto mode classifier"]
        A15["15 Containing Claude"]
    end
    subgraph M9["Module 9 · Enterprise"]
        direction TB
        A16["16 Confidential inference"]
        A19["19 Messages API to Rust"]
        A20["20 Source control at agent scale"]
        A22["22 Scaling agents at Anthropic"]
    end
    subgraph M8["Module 8 · Agentic systems"]
        direction TB
        A01["01 Building effective agents"]
        A02["02 Multi-agent research"]
        A09["09 Long-running agent harness"]
        A10["10 Planner, generator, evaluator"]
        A11["11 Managed Agents"]
        A21["21 Agent memory and dreaming"]
    end
    subgraph M7["Module 7 · Claude Code"]
        direction TB
        A08["08 Agent Skills"]
        A18["18 Parallel Claudes build a C compiler"]
    end
    subgraph M6["Module 6 · MCP"]
        direction TB
        A05["05 Writing agent tools"]
        A06["06 Advanced tool use"]
        A07["07 Code execution with MCP"]
    end
    subgraph M5["Module 5 · RAG"]
        direction TB
        A04["04 Contextual retrieval"]
    end
    subgraph M4["Module 4 · API"]
        direction TB
        A03["03 Context engineering"]
    end
    classDef covered fill:#dcfce7,stroke:#15803d,color:#111;
    classDef partial fill:#fef3c7,stroke:#b45309,color:#111;
    classDef added fill:#dbeafe,stroke:#1d4ed8,color:#111;
    class A01,A04,A08,A11,A12,A13 covered;
    class A02,A03,A05,A14 partial;
    class A06,A07,A09,A10,A15,A16,A17,A18,A19,A20,A21,A22 added;
```

## Four big ideas that run through all 22

Students remember four ideas better than twenty-two articles. Each article is an example of at least one.

```mermaid
flowchart LR
    I1(["1. Context is a budget<br/>load less, load it later"])
    I2(["2. Separate the builder from the judge<br/>measure, don't trust"])
    I3(["3. Hard limits beat good intentions<br/>contain the environment"])
    I4(["4. State lives outside the model<br/>files, logs, git, sessions"])
    I1 --- C03["03 Context engineering"] & C04["04 Contextual retrieval"] & C06["06 Advanced tool use"] & C07["07 Code execution with MCP"] & C08["08 Agent Skills"] & C02["02 Multi-agent research"]
    I2 --- C01["01 Effective agents"] & C05["05 Writing agent tools"] & C10["10 Planner, generator, evaluator"] & C12["12 Demystifying evals"] & C17["17 Infrastructure noise"] & C19["19 Messages API to Rust"] & C22["22 Scaling agents"]
    I3 --- C13["13 Sandboxing"] & C14["14 Auto mode"] & C15["15 Containing Claude"] & C16["16 Confidential inference"]
    I4 --- C09["09 Long-running harness"] & C11["11 Managed Agents"] & C18["18 C compiler"] & C20["20 Source control"] & C21["21 Agent memory"]
    classDef idea fill:#fde2cc,stroke:#c2410c,color:#111;
    class I1,I2,I3,I4 idea;
```

## All 22, with where to teach them

| # | Article (original) | Published | Home module | Status | Teach from |
|---|---|---|---|---|---|
| 01 | [Building effective agents](https://www.anthropic.com/research/building-effective-agents) | Dec 2024 | 8 | Taught | [Agentic patterns cheat sheet](../Agentic%20Systems%20%26%20Workflow%20Architecture/Agentic_Patterns_Cheat_Sheet.md), [Module 8 concepts](../Agentic%20Systems%20%26%20Workflow%20Architecture/00_Start_Here_Agentic_Concepts.md) |
| 02 | [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) | Jun 2025 | 8 | Partly: Lab 5 orchestrator-workers, Module 7 subagents | [Card 02](cards/02-multi-agent-research.md) |
| 03 | [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Sep 2025 | 4 | Partly: [Module 1 section 10.1](../GENAI-AI-ML/Claude_Course_Session1_GenAI_Foundations_Student_Guide.md), Module 7 Lab 3.2 | [Card 03](cards/03-context-engineering.md) |
| 04 | [Contextual retrieval](https://www.anthropic.com/research/contextual-retrieval) | Sep 2024 | 5 | Taught | [Module 5 learner guide](../RAG/Claude_Course_Session5_Student_Lab_Guide_2026_Claude.md), Python Labs `lab05` |
| 05 | [Writing effective tools for agents, with agents](https://www.anthropic.com/research/writing-tools-for-agents) | Sep 2025 | 6 | Partly: [MCP cheat sheet](../MCP/MCP_Cheat_Sheet.md), capstone rubric | [Card 05](cards/05-writing-agent-tools.md) |
| 06 | [Introducing advanced tool use](https://www.anthropic.com/research/advanced-tool-use) | Nov 2025 | 6 | New | [Card 06](cards/06-advanced-tool-use.md) |
| 07 | [Code execution with MCP](https://www.anthropic.com/research/code-execution-with-mcp) | Nov 2025 | 6 | New | [Card 07](cards/07-code-execution-with-mcp.md) |
| 08 | [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) | Oct 2025 | 7 | Taught | [Module 7 learner guide](../Claude-code/Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md) Lab 5.1, [Module 2 guide](../Claude-Platform-Mastery/Claude_Course_Session2_Student_Lab_Guide_2026_Claude.md) Lab 3.3, [Module 9 labs](../Enterprise%20Integration%20%26%20Deployment/labs/README.md) skill review |
| 09 | [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | Nov 2025 | 8 | New | [Card 09](cards/09-long-running-agents.md) |
| 10 | [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps) | Mar 2026 | 8 | New | [Card 10](cards/10-app-harness-design.md) |
| 11 | [Scaling Managed Agents](https://www.anthropic.com/research/managed-agents) | Apr 2026 | 8 | Taught | [Module 8 learner guide](../Agentic%20Systems%20%26%20Workflow%20Architecture/Claude_Course_Session8_Student_Lab_Guide_2026_Claude.md) Lab 8 |
| 12 | [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Jan 2026 | 10 | Taught | [Module 10 concepts](../Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/00_Start_Here_Concepts.md), [Lab C evals](../Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/labs/evals/README.md) |
| 13 | [Beyond permission prompts: sandboxing Claude Code](https://www.anthropic.com/research/claude-code-sandboxing) | Oct 2025 | 10 | Taught | [Module 10 learner guide](../Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md) section 2 |
| 14 | [How we built Claude Code auto mode](https://www.anthropic.com/research/claude-code-auto-mode) | Mar 2026 | 10 | Partly: Module 7 permission modes, Module 10 hooks | [Card 14](cards/14-claude-code-auto-mode.md) |
| 15 | [How we contain Claude across products](https://www.anthropic.com/research/how-we-contain-claude) | May 2026 | 10 | New | [Card 15](cards/15-containing-claude.md) |
| 16 | [Confidential inference via trusted virtual machines](https://www.anthropic.com/research/confidential-inference-trusted-vms) | Jun 2025 | 9 | New | [Card 16](cards/16-confidential-inference.md) |
| 17 | [Quantifying infrastructure noise in agentic coding evals](https://www.anthropic.com/research/infrastructure-noise) | Feb 2026 | 10 | New | [Card 17](cards/17-infrastructure-noise.md) |
| 18 | [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/research/building-c-compiler) | Feb 2026 | 7 | New | [Card 18](cards/18-parallel-claudes-c-compiler.md) |
| 19 | [Migrating our Messages API to Rust](https://www.anthropic.com/research/migrating-api-to-rust) | Nov 2026 | 9 | New | [Card 19](cards/19-messages-api-to-rust.md) |
| 20 | [Redesigning source control at Anthropic](https://www.anthropic.com/research/redesigning-source-control) | Oct 2026 | 9 | New | [Card 20](cards/20-redesigning-source-control.md) |
| 21 | [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory) | Nov 2026 | 8 | New | [Card 21](cards/21-agent-memory-and-dreaming.md) |
| 22 | [Evidence from scaling agents at Anthropic](https://www.anthropic.com/institute/scaling-agents) (Anthropic Institute) | Dec 2026 | 9 | New | [Card 22](cards/22-scaling-agents-at-anthropic.md) |

## Suggested order inside each module

| Module | Cards, in teaching order | Fits best |
|---|---|---|
| 4 | 03 | Before the context management part of the project |
| 6 | 05, 06, 07 | After the capstone server works: "now you have 50 servers" |
| 7 | 14 (what auto mode does), 18 | 18 as the closing case study |
| 8 | 02, 09, 21, 10 | 02 after Lab 5, 10 after Lab 6, 09 and then 21 before the capstone |
| 9 | 16, 19, 20, 22 | Security and data residency (16), then migration and platform case studies, then 22 as the operating-model evidence |
| 10 | 17, 14 (how it is built), 15 | 17 in Lab C, then 14 and 15 to close the guardrails section |

## Checking this folder

```bash
python run_all_checks.py
```

Run it inside this folder. It checks, with no network and no API key, that all 22 articles appear in the
table with an anthropic.com link, that every card has a diagram, a source link and both check questions,
and that every relative link resolves. It also checks that the gallery lists all 22 articles with the same
links and that the poster has 22 tiles and matches `tools/build_gallery.py`.
`programme/run_all_checks.py` runs it too.
