# Learning objectives

Each objective names what the learner will be able to do, the Bloom level, and where it is assessed.
Levels follow the revised Bloom taxonomy: Remember, Understand, Apply, Analyse, Evaluate, Create.
Lab numbers refer to the current learner guide for each module (the `_2026_Claude` file listed in the
[programme guide](README.md#modules)).

## Programme outcomes

From the syllabus (`Training/Course-Materials-2026/CCA_Syllabus_v3.0_2026.docx`). On completion,
learners will be able to:

1. Design production architectures on Claude, choosing a model for each task (Evaluate, Create).
2. Build tool-using agents and orchestrated workflows, and choose between a workflow and an agent (Create, Evaluate).
3. Integrate Claude through the Messages API, MCP servers and Claude Code, and secure those integrations (Apply, Create).
4. Measure quality with evaluations and keep it in production with tracing, guardrails and regression gates (Analyse, Create).
5. Plan an enterprise rollout: identity, data controls, governance, cost and change management (Evaluate).
6. Explain how GenAI works and use Claude well, safely and with judgment (Understand, Apply).

## Module 1: AI Fluency Foundations

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Explain how an LLM is trained and generates text, including tokens, context windows and why it can be wrong | Understand | GenAI guide Labs 1.1 to 4.1, knowledge check |
| Distinguish AI, ML, deep learning and GenAI, and pick the right one for a business problem | Analyse | Lab 2.1 |
| Explain chunking, embeddings, vector search and RAG, and how RAG differs from a plain chatbot | Understand | Labs 5.1 to 8.1 |
| Choose between prompting, RAG and fine-tuning for a scenario, with a reason | Evaluate | Section 10.8, Lab 10.1 |
| Apply the 4D framework (Delegation, Description, Discernment, Diligence) to a real work task | Apply | AI Fluency workbook Labs 1 to 5 |
| Detect a hallucination and verify a claim before relying on it | Evaluate | Workbook Lab 2, Lab 4 |

## Module 2: Claude Platform Mastery

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Choose between Chat, Cowork and Code for a task and justify the choice | Evaluate | Labs 2.1, 2.2 |
| Set up a Project with knowledge and instructions, and produce and iterate an Artifact | Apply | Labs 3.1, 3.2 |
| Trigger and explain a Skill | Understand | Lab 3.3 |
| Use enterprise search and Research mode, and steer research towards trusted sources | Apply | Labs 4.1 to 4.3 |
| Configure standing context (global instructions, Cowork projects, plugins) | Apply | Labs 5.1 to 5.3 |
| Supervise a browser or Office task and decide where a human must check the result | Evaluate | Labs 6.1 to 6.3 |

## Module 3: Prompt Engineering & Evaluation

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Rewrite a vague prompt into a specific one using clear instructions and XML tags | Apply | Labs 1.1, 1.2 |
| Use few-shot examples and step-by-step reasoning to improve a classification | Apply | Labs 2.1, 2.2 |
| Design a system prompt with an enterprise guardrail | Create | Labs 3.1, 3.2 |
| Get guaranteed JSON with structured outputs instead of asking nicely | Apply | Labs 4.1, 4.2 |
| Build a test set and grade outputs with code-based and model-based graders | Create | Labs 5.1 to 6.3 |
| Interpret an eval report and decide whether a prompt change is safe to ship | Evaluate | Lab 7.1, Python Labs `lab03` |

## Module 4: Building with the Claude API

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Make authenticated Messages API calls with the SDK and raw HTTP | Apply | Labs 1.1, 1.2 |
| Manage conversation state in a stateless API | Apply | Labs 2.1, 2.2 |
| Control cost and depth with effort, and stream responses | Apply | Lab 3.1, 3.2, Lab 9.1 |
| Implement a complete tool-use loop with strict tools and parallel calls | Create | Labs 4.1 to 5.2, Python Labs `lab04` |
| Use adaptive thinking, images, PDFs, citations, the Files API and prompt caching, and measure their effect | Apply, Analyse | Labs 6.1 to 7.2, Lab 9.1 |
| Build an end-to-end analysis with code execution and context management | Create | Module project |

## Module 5: RAG & Knowledge Architecture

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Chunk a document with contextual headers and justify the chunk size | Apply | Labs 2.1, 2.2 |
| Explain and compute embedding similarity | Understand, Apply | Labs 3.1, 3.2 |
| Compare BM25 and embeddings on the same queries and explain the difference | Analyse | Labs 4.1, 4.2 |
| Build hybrid retrieval with rank fusion and grounded answers with citations | Create | Lab 5.1, Lab 6.1, Python Labs `lab05` |
| Measure retrieval quality with a retrieval eval | Evaluate | Lab 6.1 |

## Module 6: Model Context Protocol

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Explain MCP's hosts, clients, servers, tools, resources and prompts | Understand | Labs 2.1 to 4.2 |
| Inspect and test a server over stdio and HTTP, by hand and in code | Apply | Labs 2.1 to 5.2 |
| Connect a server to Claude Code and Claude apps by URL and diagnose a failing connection | Apply, Analyse | Labs 6.1 to 6.5 |
| Secure a server: least privilege, validation, untrusted content, audit logging | Create | Lab 8.1, Python Labs `lab06` |
| Build an MCP server for an enterprise use case | Create | Capstone (IT helpdesk server and tests) |

## Module 7: Claude Code & Developer Toolchains

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Use the explore, plan, code, commit workflow on a real codebase and undo safely | Apply | Labs 1.1 to 2.2, `check_lab.py 1` and `2` |
| Write and maintain CLAUDE.md and path-scoped rules, and manage context | Create | Labs 3.1, 3.2, 8.1 |
| Build a subagent, a skill and a hook, and connect an MCP server | Create | Labs 4.1 to 6.1 |
| Tell advisory controls from enforced ones and choose the right one | Evaluate | Lab 8.2 |
| Automate with the Agent SDK and GitHub Actions | Apply | Labs 6.2, 6.3 |

## Module 8: Agentic Systems & Workflow Architecture

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Implement the agent loop with a step cap | Apply | Lab 1 |
| Implement chaining, routing, parallelisation, orchestrator-workers and evaluator-optimizer | Create | Labs 2 to 6 |
| Add human approval and guardrails at the right points | Create | Lab 7 |
| Decide between a workflow and an agent for a scenario | Evaluate | Classification workshop |
| Run the same agent hosted on Managed Agents and compare | Analyse | Lab 8 |
| Build a triage agent that passes its checker | Create | Capstone |

## Module 9: Enterprise Integration & Deployment

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Choose a model per task using measured accuracy, latency and cost | Evaluate | Model workshop, Lab 1, Python Labs `lab09` |
| Explain how enterprise search respects permissions | Understand | Labs 3.1, 3.2 |
| Review a skill or plugin before people install it | Evaluate | Review workshop, Lab 4 |
| Design governance: who gets what, managed settings, SSO and data controls | Create | Lab 2, Lab 5 |
| Design and present a rollout plan | Create | Rollout workshop, capstone rubric |

## Module 10: Observability, Guardrails & AI-Native Operating Model

| By the end, learners will be able to | Bloom | Assessed by |
|---|---|---|
| Turn on telemetry and read a trace of an agent run | Apply, Analyse | Labs 1.1, 1.2, 7.1 |
| Compare prompt-level and enforced guardrails and add a human checkpoint | Evaluate, Create | Labs 2.1, 2.2 |
| Turn a real failure into a regression case and a CI gate | Create | Labs 3.1, 3.2, 7.2 |
| Red-team a prompt and measure attack success | Analyse | Lab 7.3 (optional) |
| Plan how roles and review processes change in an AI-native team | Evaluate | Operating model workshops |
| Write an incident runbook from traces | Create | Capstone with rubric |
