---
name: problem-framing
description: Turns a vague business question into one sharp, decision-focused problem statement and a MECE issue tree of testable hypotheses. Use at the start of any consulting, strategy or transformation piece of work, or when the user says the question is unclear, too broad, or "where do we start".
---

# Problem framing

Frame the problem before anyone analyses anything. A good frame names the decision, the owner,
the measure of success and the limits, then breaks the question into parts that can each be
answered with evidence.

## When to use

- A stakeholder has asked a broad question ("fix our margin", "should we go into X").
- A team is about to start analysis and has not agreed what decision it supports.
- Work has drifted and needs re-scoping.

## Inputs to gather

Ask for whatever is missing, at most three questions at a time:

1. The question as the decision maker phrased it, in their words.
2. Who makes the final decision, and by when.
3. What success looks like, with a number if possible.
4. What is out of scope or fixed (budget, regulation, brand, people).
5. What has already been tried or ruled out.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- If the user wants to move on without answers, state your assumptions and continue.

## Method

1. **Restate the question as a decision.** Rewrite it as "Should [owner] [action] in order to
   [measurable outcome] by [date], given [constraints]?" If it cannot be phrased as a decision,
   say what decision it feeds.
2. **Write the problem statement with SMART parts.** Specific, Measurable, Actionable for the
   owner, Relevant to the stated goal, Time-bound.
3. **Separate symptoms from causes.** List what people observe (symptoms) apart from what might
   be driving it (candidate causes).
4. **Build the issue tree.** Split the key question into 3 to 5 branches that are mutually
   exclusive and collectively exhaustive (MECE). Split each branch once more. Prefer a
   recognised logic, such as revenue minus cost, volume times price, or where to play versus how
   to win.
5. **Turn the leaves into hypotheses.** For each leaf write one falsifiable statement and the
   evidence that would prove or disprove it.
6. **Prioritise.** Mark each hypothesis High, Medium or Low on impact if true and on ease of
   testing. Recommend the first three to test.
7. **Test MECE.** Check for overlaps between branches and for anything the tree leaves out.
   Fix them before you output.

## Quality checks

- The key question is one sentence and contains a decision verb.
- No two branches could both claim the same fact (mutually exclusive).
- Nothing obvious is missing (collectively exhaustive). Name any gap you chose to accept.
- Every hypothesis can be proved wrong with data the team could get.

## Output template

```markdown
## Problem frame: [short title]

**Key question:** Should [owner] [action] to [outcome] by [date]?
**Decision owner and date:** [name or role], [date]
**Success measure:** [metric and target]
**Constraints and out of scope:** [list]

### Symptoms versus candidate causes
| Symptom we observe | Candidate causes |
|---|---|

### Issue tree
- 1. [Branch]
  - 1.1 [Sub-branch]
  - 1.2 [Sub-branch]
- 2. [Branch]
  - 2.1 ...

### Hypotheses to test
| # | Hypothesis | Evidence that would prove or disprove it | Impact | Ease |
|---|---|---|---|---|

**Test first:** [three hypothesis numbers and why]
**Assumptions made:** [list, or "none"]
```

## Works well with

Next: `situation-assessment` to gather facts, then `assumption-audit` to stress-test the frame.
