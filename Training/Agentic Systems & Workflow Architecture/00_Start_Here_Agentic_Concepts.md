# Part A: Agentic systems in plain language

Read this before the labs (about 30 minutes). Every diagram here has a lab that runs it, so you will see each idea
working, offline, before you pay for a single API call.

**The one idea to keep:** start with the simplest thing that works. One good prompt beats a workflow. A workflow
beats an agent. Add a step only when you can name what it fixes.

![The pattern ladder: from one call to a hosted agent](assets/pattern_ladder.svg)

---

## 1. The building block: the augmented LLM

Every pattern in this module is the same building block arranged differently: a model that can call **tools**,
**retrieve** information and keep **memory**.

```mermaid
flowchart LR
    In([Input]) --> LLM["LLM"]
    LLM --> Out([Output])
    LLM <-->|"call / result"| T["Tools<br/>(run code, look things up, act)"]
    LLM <-->|"query / documents"| R["Retrieval<br/>(search your data)"]
    LLM <-->|"read / write"| M["Memory<br/>(what happened before)"]
```

A model on its own only knows what is in the prompt. It does not know today's date, your contract's end date or
whether a test passed. Tools give it **ground truth**: real results from your systems.

## 2. Workflow or agent?

Anthropic draws a clear line between the two:

- **Workflow:** your code decides the steps. The model fills in each step.
- **Agent:** the model decides the steps, calling tools in a loop until the job is done.

```mermaid
flowchart TB
    subgraph W["Workflow: the path is fixed in code"]
        direction LR
        W1[Step 1] --> W2[Step 2] --> W3[Step 3]
    end
    subgraph A["Agent: the model chooses the path"]
        direction LR
        A1((LLM)) -->|"which tool next?"| A2[Tool]
        A2 -->|result| A1
        A1 -->|"done"| A3([Answer])
    end
```

| | Workflow | Agent |
|---|---|---|
| Who picks the next step | your code | the model |
| Predictable cost and time | yes | less so |
| Easy to test | yes, step by step | harder: test the outcomes |
| Best for | tasks with known steps | open-ended tasks where steps can't be listed in advance |

## 3. The agent loop (Lab 1)

![The agent loop, animated](assets/agent_loop.svg)

```mermaid
sequenceDiagram
    participant U as You
    participant C as Your code (the loop)
    participant M as Claude
    participant T as Tools
    U->>C: question
    C->>M: question + tool list
    M-->>C: tool_use: get_contract("Nimbus")
    C->>T: run get_contract
    T-->>C: {"end": "2026-09-25", "notice_days": 30, ...}
    C->>M: tool_result
    M-->>C: tool_use: days_between(...)
    C->>T: run days_between
    T-->>C: 25
    C->>M: tool_result
    M-->>C: final answer (no more tool calls)
    C-->>U: "Deadline 26 August: 25 days left"
```

Three rules make a loop safe: **a step limit** (it always ends), **errors go back to the model** as `is_error`
instead of crashing, and **every result goes back in one message** when Claude asks for several tools at once.

## 4. The five workflow patterns

### 4.1 Prompt chaining with a gate (Lab 2)

Split a task into fixed steps. Check the output in code between steps, and stop early if it is wrong.

```mermaid
flowchart LR
    In([Contract notes]) --> S1["Step 1: extract<br/>fields as JSON"]
    S1 --> G{"Gate in code:<br/>5 records? valid dates?"}
    G -->|pass| S2["Step 2: risk rule<br/>(plain code)"]
    S2 --> S3["Step 3: summary<br/>for a manager"]
    S3 --> Out([Report])
    G -->|fail| X([Stop and report the problem])
```

Use it when each step is easier than the whole and you can check the handover.

### 4.2 Routing (Lab 3)

Classify the input, then send it to the handler that fits: a cheap model, a stronger model, a person or a canned reply.

```mermaid
flowchart LR
    In([Request]) --> C{"Classifier<br/>(fast model)"}
    C -->|LOOKUP| F["Fast model<br/>low effort"]
    C -->|ANALYSIS| S["Smart model<br/>medium effort"]
    C -->|ACTION| H["Human queue<br/>(no model call)"]
    C -->|OFF_TOPIC| K["Canned reply"]
    C -.->|"low confidence"| S
```

Use it when inputs fall into clear groups that need different treatment, often to save money.

### 4.3 Parallelization (Lab 4)

Two flavours. **Sectioning** splits the work into independent parts. **Voting** runs the same task several times.

```mermaid
flowchart LR
    subgraph Sectioning
        direction LR
        C1([Clause]) --> L[Legal reviewer]
        C1 --> Fi[Finance reviewer]
        C1 --> Se[Security reviewer]
        L --> J1[Combine]
        Fi --> J1
        Se --> J1
    end
    subgraph Voting
        direction LR
        C2([Clause]) --> V1[Vote 1]
        C2 --> V2[Vote 2]
        C2 --> V3[Vote 3]
        V1 --> J2{"Majority +<br/>agreement"}
        V2 --> J2
        V3 --> J2
        J2 -.->|"split vote"| P[Person decides]
    end
```

Use sectioning when focused prompts beat one prompt doing everything. Use voting when you want confidence, and treat
a split vote as a signal, not an answer.

### 4.4 Orchestrator-workers (Lab 5)

A planner decides the subtasks at run time, workers do them in parallel, and a synthesizer combines the results.

```mermaid
flowchart TB
    G([Goal]) --> O["Orchestrator<br/>plans subtasks as JSON"]
    O --> Gate{"Gate in code:<br/>known vendors, max N"}
    Gate --> W1[Worker 1]
    Gate --> W2[Worker 2]
    Gate --> W3[Worker 3]
    Gate -.->|rejected| R([Report what was not done])
    W1 --> Sy[Synthesizer]
    W2 --> Sy
    W3 --> Sy
    Sy --> Out([Brief])
```

The difference from sectioning: nobody wrote the subtask list in advance. That is also why it needs a gate.

### 4.5 Evaluator-optimizer (Lab 6)

One call writes, another judges, and the feedback goes back until the draft passes or the round limit is reached.

```mermaid
flowchart LR
    T([Task]) --> Gen[Generator]
    Gen --> D[Draft]
    D --> E1{"Checks in code<br/>(exact facts)"}
    E1 -->|fail| FB[Feedback]
    E1 -->|pass| E2{"Model grader<br/>(rubric: tone, clarity)"}
    E2 -->|fail| FB
    FB -->|"round < limit"| Gen
    E2 -->|pass| Out([Final draft])
    FB -.->|"limit reached"| P([A person finishes it])
```

Use it when you can say clearly what "good" looks like. Put every check you can in code: it is cheap and exact.

## 5. Agents that act: guardrails (Lab 7)

When an agent can change things (send an email, cancel a contract, page someone), add controls around the tools,
not just the prompt.

```mermaid
flowchart LR
    M((Claude)) -->|"read tool"| R[Runs at once]
    M -->|"write tool"| P{"Policy check<br/>in code"}
    P -->|blocked| B[is_error: blocked]
    P -->|ok| H{"Person<br/>approves?"}
    H -->|yes| Run[Runs]
    H -->|no| D["is_error: declined,<br/>don't retry"]
    R --> Log[(Audit log)]
    B --> Log
    Run --> Log
    D --> Log
```

| Guardrail | What it stops |
|---|---|
| Step limit | a loop that never ends |
| Policy check in code | actions your rules forbid, whatever the model says |
| Human approval | irreversible actions without a person's yes |
| Audit log | "what did the agent do?" with no answer |
| Least privilege | the agent can only reach the tools this task needs |

## 6. Hosted agents: brain, hands and session (Lab 8)

With **Claude Managed Agents** (beta), Anthropic runs the loop and the sandbox for you. Its engineering team
describes three parts that can fail or scale separately:

![Brain, hands and session](assets/brain_hands_session.svg)

- **Brain:** the model plus the harness (the loop).
- **Hands:** the sandbox where tools run (bash, files).
- **Session:** an append-only event log, so a run can be resumed after a failure.

You create an **Agent** and an **Environment** once, then a **Session** for each job, and talk to it with **events**.

## 7. Which pattern? A decision tree

```mermaid
flowchart TB
    Q1{"Does one well-written<br/>prompt do the job?"} -->|yes| A1([Single call. Stop here.])
    Q1 -->|no| Q2{"Can you list the<br/>steps in advance?"}
    Q2 -->|yes| Q3{"Do inputs need<br/>different handling?"}
    Q3 -->|yes| A2([Routing])
    Q3 -->|no| Q4{"Are the parts<br/>independent?"}
    Q4 -->|yes| A3([Parallelization])
    Q4 -->|no| A4([Prompt chaining])
    Q2 -->|no| Q5{"Can a planner split it<br/>into subtasks?"}
    Q5 -->|yes| A5([Orchestrator-workers])
    Q5 -->|no| A6([Agent loop, with guardrails])
    A4 -.-> Q6{"Is there a clear<br/>quality bar?"}
    A5 -.-> Q6
    A6 -.-> Q6
    Q6 -->|yes| A7([Add evaluator-optimizer])
```

## 8. Glossary

| Term | Meaning |
|---|---|
| Augmented LLM | a model with tools, retrieval and memory |
| Ground truth | a real result from a tool, not the model's guess |
| Tool use | the model asks your code to run a function; your code returns a `tool_result` |
| Structured output | the reply is JSON that matches a schema you give (`output_config.format`) |
| Effort | how hard the model thinks (`output_config.effort`: low to max) |
| Gate | a check in code between steps that can stop the workflow |
| Harness | the code that runs the loop: sends messages, runs tools, keeps history |
| Sandbox | an isolated computer where an agent's tools run |
| Session | one run of a hosted agent, kept as an event log |
| Human in the loop | a person approves certain actions before they run |

## 9. Checkpoint quiz

Answer in one line each, then check below.

1. What is the difference between a workflow and an agent?
2. A chain extracts JSON, then writes a report. What goes between the two steps, and why?
3. Your router sends 80% of requests to a cheap model. What happens to a request the classifier is unsure about?
4. Three votes come back YES, NO, YES. What should the system do?
5. Why does an orchestrator need a gate when sectioning does not?
6. Name two checks you would put in code rather than in a grader prompt.
7. Which guardrail stops an agent that keeps calling tools forever?
8. In Managed Agents, which objects do you create once and which every run?

<details>
<summary>Answers</summary>

1. In a workflow your code decides the steps; in an agent the model decides them.
2. A gate in code that checks the JSON (count, dates, known values), so bad data stops before it costs more calls.
3. It goes to the stronger model (or a person): low confidence escalates instead of guessing.
4. Treat the split as a sign the input is ambiguous and send it to a person; don't just trust the majority.
5. Because the planner invents the subtasks at run time and can ask for work you have no data for.
6. Any exact fact: an ID or reference is present, a date is right, a word limit, banned phrases, no placeholders.
7. The step limit.
8. Agent and Environment once; a Session (and its events) every run.
</details>

---

**Next:** Part B, the labs: [`Claude_Course_Session8_Student_Lab_Guide_2026_Claude.md`](Claude_Course_Session8_Student_Lab_Guide_2026_Claude.md).

Sources: Anthropic, "Building Effective Agents" (<https://www.anthropic.com/research/building-effective-agents>) and
"Scaling Managed Agents: Decoupling the brain from the hands" (<https://www.anthropic.com/engineering/managed-agents>).
