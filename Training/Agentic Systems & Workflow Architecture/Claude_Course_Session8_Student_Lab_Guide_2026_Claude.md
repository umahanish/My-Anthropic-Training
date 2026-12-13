# Agentic Systems & Workflow Architecture: Student Lab Guide (2026)
### Module 8: design patterns for production agents

**Before this guide:** read [Part A, the concepts](00_Start_Here_Agentic_Concepts.md) (30 minutes, with diagrams).
**After it:** the [capstone](capstone/README.md). Keep the [cheat sheet](Agentic_Patterns_Cheat_Sheet.md) open while you work.

Every lab uses the same scenario: five vendor contracts, and "today" fixed at **1 August 2026**, so every answer has an
answer key. Each lab runs three ways:

| Mode | Command | Needs | Cost |
|---|---|---|---|
| Mock | `python lab1_agent_loop.py --mock` | nothing | free |
| Wire test | `LAB_WIRE_TEST=1 python lab1_agent_loop.py` (PowerShell: `$env:LAB_WIRE_TEST=1`) | nothing | free: the real SDK builds each request and a local checker rejects anything the API would reject |
| Live | `python lab1_agent_loop.py` | `ant auth login` or `ANTHROPIC_API_KEY` | a few cents per lab |

Mock mode replays a scripted Claude, so the output below is exactly what you will see. Live answers are worded
differently, but the **CHECKPOINT** line checks the facts, not the wording.

**Setup (once)**
```bash
cd "Training/Agentic Systems & Workflow Architecture"
python -m venv .venv
# Windows:      .\.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux:  .venv/bin/python -m pip install -r requirements.txt
cd labs
```
For live runs, sign in once with `ant auth login` (opens a browser), or put `ANTHROPIC_API_KEY=...` in a `.env` file
in this folder or the repository root. The labs use `claude-haiku-5-5` (fast) and `claude-sonnet-5-5` (smart); set
`LAB_FAST_MODEL` or `LAB_SMART_MODEL` to try others.

| Part | Labs | Time |
|---|---|---|
| B1. The loop | Lab 0 (Workbench), Lab 1 | 35 min |
| B2. Workflows | Labs 2 to 6 | 2 h |
| B3. Agents that act | Lab 7, Lab 8 | 50 min |
| C. Design | Workshop, design project | 60 min |
| D. Apply | Capstone | 60 to 90 min |

---

## B1. The loop

### Lab 0: watch Claude ask for ground truth (Workbench, 10 min)

1. In the Console Workbench, with no tools, ask: `How many days do we have to cancel the Nimbus Cloud Services contract?`
2. Claude can only guess or ask you. It has no way to look.
3. Add a tool named `get_contract` with one string input, `vendor`. Ask again. This time Claude asks for the tool
   instead of guessing: it wants ground truth before it answers. Lab 1 does the same in code.

### Lab 1: the agent loop (`lab1_agent_loop.py`, 25 min)

![The agent loop](assets/agent_loop.svg)

**What you build:** a manual loop with three strict tools (`get_contract`, `get_todays_date`, `days_between`).

```bash
python lab1_agent_loop.py --mock
```

**Expected output (mock)**
```text
step 1  Claude -> get_contract({"vendor": "Nimbus Cloud Services"})
step 1  Claude -> get_todays_date({})
step 2  Claude -> days_between({"start": "2026-08-01", "end": "2026-08-26"})
         tool   -> 25
step 3  Claude -> final answer (stop_reason=end_turn)
...
CHECKPOINT ground truth: deadline 2026-08-26, 25 days left | answer matches: yes
```

**Read the code:** find the three lines that make the loop safe.
1. `for step in range(1, max_steps + 1)`: the loop always ends.
2. `execute()` returns `is_error: True` instead of crashing.
3. All `tool_result` blocks go back in **one** user message, and `response.content` is appended whole.

**Try**
- `--max-steps 1`: the loop stops with `STOPPED` and no answer. What would you show a user then?
- `--break-tool`: the contract tool fails. Claude says it could not check, instead of inventing a date.
- Live: `--question "Which contract has the most days left before its deadline?"`. Count the tool calls.

**Debrief:** step 1 asks for two tools at once. Why must both results go back in the same message?

---

## B2. Workflows (your code decides the path)

### Lab 2: prompt chaining with a gate (`lab2_prompt_chaining.py`, 25 min)

```mermaid
flowchart LR
    N([Notes]) --> E["1. Extract JSON<br/>fast model"] --> G{"Gate<br/>in code"}
    G -->|pass| R["2. Risk rule<br/>plain Python"] --> S["3. Summary<br/>smart model"]
    G -->|fail| X([Stop])
```

**What you build:** extraction with a JSON schema, a gate, the risk rule in code, then a summary.

**Expected output (mock):** five extracted records, `GATE PASSED`, five risk labels that match the answer key, a
three-sentence summary, then `CHECKPOINT risk labels correct: 5/5`.

**Try:** `--bad-input` swaps in a vague note about Vertex. Expected: `GATE FAILED, stopping before step 2`, and no
money spent on steps 2 and 3.

**Debrief:** step 2 is plain Python, not a model call. When is "no model at all" the best step in a chain?

### Lab 3: routing (`lab3_routing.py`, 25 min)

**What you build:** a fast classifier (LOOKUP, ANALYSIS, ACTION, OFF_TOPIC, with a confidence score) that sends each of
six requests to the fast model, the smart model, a human queue or a canned reply.

**Expected output (mock)**
```text
1. [fast  ] What is the annual value of the Nimbus contract?
2. [smart ] Given all five contracts, which cancellations save the most ...
3. [human ] Please cancel the Alderwood contract today.
4. [canned] What's the weather like in Doha this weekend?
...
CHECKPOINT routes as expected: 6/6
```
Request 6 is classified LOOKUP with low confidence (0.55), so it is escalated to the smart model.

**Try**
- `--threshold 0.5`: the unsure request stays on the fast model, and the checkpoint drops to 5/6.
- `--no-router`: everything goes to the smart model. Compare the cost line with the routed run.

**Debrief:** the ACTION request never reaches a model. Why is that the safest route?

### Lab 4: parallelization (`lab4_parallelization.py`, 20 min)

**What you build:** sectioning (legal, finance and security reviewers read one clause at the same time) and voting
(three answers to one yes/no question, with the majority and the level of agreement).

**Expected output (mock)**
```text
  legal    HIGH   Auto-renews for 12 months unless written notice arrives 30 days before the term ends.
  finance  MEDIUM A renewal can raise fees by up to 9% with no cap on later years.
  security MEDIUM Data is deleted 15 days after termination: plan an export before you cancel.
  wall time 0.60s with 5 worker(s)
Voting: ['YES', 'YES', 'YES'] -> majority YES, agreement 100%
```

**Try**
- `--serial`: one call at a time. Wall time triples (about 1.8 s in mock).
- `--tricky`: an ambiguous clause. The vote splits (67%) and the lab sends it to a person.

**Debrief:** a 2-to-1 vote still has a majority. Why hand it to a person anyway?

> Note: the earlier voting lab marked "Monitor" as the right answer for Nimbus. Under the course's risk rule Nimbus has
> 25 days left, so it is **HIGH**. All labs now share one answer key, in `labs/contracts_data.py`.

### Lab 5: orchestrator-workers (`lab5_orchestrator_workers.py`, 25 min)

**What you build:** a smart planner returns subtasks as JSON; a gate in code accepts only vendors on file (and at most
N workers); fast workers run in parallel; each worker's numbers are checked; a synthesizer writes the brief.

**Expected output (mock)**
```text
Gate: 3 accepted, 1 rejected
  rejected  Orion Data Systems: no contract on file
Workers (checked against the contract data):
  Nimbus Cloud Services          2026-08-26   25 days HIGH   ok
  BrightPath Security Solutions  2026-08-26   25 days HIGH   ok
  Vertex Networking Group        2026-09-06   36 days MEDIUM ok
CHECKPOINT gate rejected 1 | workers correct 3/3 | plan covers the 60-day contracts: yes
```

**Try**
- `--no-gate`: a worker is sent to "Orion" with no data. The schema forces an answer, so it invents a deadline, and
  the brief repeats it as fact. This is the lab's key lesson.
- `--max-workers 2`: the gate trims the plan, and the checkpoint shows the plan no longer covers everything.

**Debrief:** where else could a planner ask for work you can't do? (Unknown systems, other teams' data, actions.)

### Lab 6: evaluator-optimizer (`lab6_evaluator_optimizer.py`, 20 min)

**What you build:** a generator writes a non-renewal email to Nimbus. Code checks the facts (contract reference, end
date, 150 words, no "discount" or "reconsider", no placeholders). Only then does a model grade the tone against a
rubric. Feedback goes back for up to three rounds.

**Expected output (mock):** round 1 fails five code checks (so the grader is never called); round 2 passes the code
checks and the grader; `CHECKPOINT passed: yes after 2 round(s) of at most 3`.

**Try:** `--rounds 1`. Expected: `STOPPED after 1 round(s) without a pass. A person should finish this draft.`

**Debrief:** why run the code checks before the model grader?

---

## B3. Agents that act

### Lab 7: human approval and guardrails (`lab7_human_approval.py`, 25 min)

**What you build:** an agent with two read tools and one write tool, `send_cancellation_notice`. The write tool passes
a policy check in code, then waits for your y/n. Every call goes into an audit log. Nothing is really sent.

```bash
python lab7_human_approval.py --mock                 # you approve or decline each notice
python lab7_human_approval.py --mock --approve none  # decline everything
```

**Expected output (`--approve none`)**
```text
         send_cancellation_notice: declined by a person
I did not send any notices: both were declined, so I did not retry them. ...
CHECKPOINT notices sent 0 | write calls 2 | every write passed the approval gate: yes
```

**Try (live):** `--goal "Cancel the Fixed-Term Consulting contract"`. The policy check blocks it (the contract does not
auto-renew) before you are even asked.

**Debrief:** the system prompt also tells Claude that notices need approval. Why is the check in code still needed?

### Lab 8: the same agent, hosted (Managed Agents, 25 min)

Follow [`managed_agents/README.md`](managed_agents/README.md). Without a key, run `python run_session.py --dry-run`
and walk through the four objects (Agent, Environment, Session, Events) with your trainer.

![Brain, hands and session](assets/brain_hands_session.svg)

**Debrief:** which would you choose for a Slack bot that answers quick questions? For an overnight job that reviews
500 contracts with nobody watching? (A Messages API workflow for the first; a hosted agent for the second.)

---

## C. Design

### Workshop: classify seven scenarios (25 min, groups of 3)

For each, choose: single call, prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer or
a full agent. Justify in one sentence. Use the decision tree in Part A, section 7.

1. Translate a customer email, then check the translation keeps the original tone.
2. Handle incoming support tickets: general questions, refunds and technical bugs, each needing different tools.
3. Review a pull request for security issues and style issues, where two focused reviewers beat one.
4. Resolve a GitHub issue that may need changes to an unknown number of files.
5. Answer "what's the capital of France?" inside a support chat.
6. Migrate 2,000 files from one framework to another, each needing a different kind of change.
7. Write a vendor letter that must quote the contract reference, state the end date and stay under 150 words.

<details>
<summary>Suggested answers (discuss first)</summary>

1. Prompt chaining with a gate (translate, then check). 2. Routing. 3. Parallelization (sectioning).
4. A full agent, or orchestrator-workers. 5. A single call: no pattern needed. 6. Orchestrator-workers.
7. Evaluator-optimizer: the rules are clear and mostly checkable in code.
</details>

**Debrief:** which one did your group disagree on most? That task sits on the boundary between two patterns, and most
real tasks do.

### Design project: one agent, three kinds of extension (35 min)

A production agent usually combines **built-in tools** (code execution), **Skills** (packaged know-how, from Module 3)
and **MCP servers** (your systems, from Module 6). On paper or a whiteboard, design one agent for this task:

> "Using our contract-review approach, look up every contract, and calculate the total annual value we would stop
> paying if we let every HIGH or MEDIUM contract lapse."

1. Draw it as a Mermaid flowchart: which part does the Skill handle (the risk rule), which the MCP tool (the data),
   and which code execution (the sum)?
2. Decide where it runs. If it runs on **Managed Agents**, your MCP server must be reachable at a public HTTPS URL:
   a hosted agent cannot reach `localhost`. If the server only runs on your laptop, keep the loop in your own code
   (Labs 1 and 7) and call the server from there.
3. Mark every write action and say which guardrail from Lab 7 it needs.

Answer key: Nimbus ($63,000) and BrightPath ($24,000) are HIGH and Vertex ($19,500) is MEDIUM, so the total is
**$106,500 a year**.

---

## D. Apply

Go to the [capstone](capstone/README.md): an IT incident triage workflow that uses routing, sectioning,
evaluator-optimizer and an approval gate together, graded offline by `check_capstone.py`.

**Course debrief:** which architectural decision from this module are you most likely to get wrong on a real project,
and what would help you catch it?

---

### Reference

- Anthropic, "Building Effective Agents": <https://www.anthropic.com/research/building-effective-agents>
- Anthropic, "Scaling Managed Agents: Decoupling the brain from the hands": <https://www.anthropic.com/engineering/managed-agents>
- Managed Agents docs: <https://platform.claude.com/docs/en/managed-agents/overview>
- More practice: [`../Python-Labs-2026/lab08_parallel_orchestrator.py`](../Python-Labs-2026/lab08_parallel_orchestrator.py)
  (a parallel orchestrator with a cost report).
