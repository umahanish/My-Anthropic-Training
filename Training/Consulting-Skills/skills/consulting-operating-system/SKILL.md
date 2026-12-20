---
name: consulting-operating-system
description: Runs a full consulting engagement end to end, moving through framing, diagnosis, strategy, planning and communication stages, choosing the right consulting method at each stage and keeping a running engagement log. Use when the user wants help with a whole strategy or transformation problem from start to finish, asks "how should we approach this engagement", or wants a repeatable consulting workflow.
---

# Consulting operating system

This skill is the conductor. It runs an engagement as a sequence of stages, uses the matching
consulting method at each one, and keeps a short log so work is never repeated or lost.

## When to use

- The user brings a whole problem, not one task ("help me with this strategy question").
- A team wants a repeatable way to run engagements.
- The user is unsure which method to apply next.

## Inputs to gather

1. The business question and the decision maker.
2. Any material already available (case notes, data, interview notes).
3. The deadline and the final deliverable expected (memo, deck, roadmap).

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Pause at the end of each stage and ask the user to confirm before moving on. The user stays in
  charge of direction.

## Method

Work through the five stages in order. At each stage, use the named skill if it is installed and
enabled. If it is not, apply the same method in brief and say which skill would go deeper.

| Stage | Goal | Skills to use |
|---|---|---|
| 1. Frame | Agree the decision and the hypotheses | `problem-framing`, `assumption-audit` |
| 2. Diagnose | Build the fact base | `situation-assessment`, `market-mapping`, `competitive-intelligence`, `customer-segmentation`, `profit-pool-analysis` |
| 3. Shape strategy | Generate, test and value options | `strategic-options`, `pricing-strategy`, `business-case`, `portfolio-review`, `war-gaming` |
| 4. Plan delivery | Make it executable | `operating-model-design`, `initiative-prioritization`, `transformation-roadmap`, `risk-mitigation`, `kpi-architecture` |
| 5. Align and decide | Win support and a decision | `stakeholder-alignment`, `narrative-builder`, `decision-memo` |

1. **Plan the engagement.** From the question and deadline, choose which stages and skills are
   needed. Small questions may need only two or three skills. Show the plan and get a yes.
2. **Run each stage.** Produce that stage's output using its skill's template.
3. **Update the engagement log** after every stage (see the template below): decisions made,
   hypotheses confirmed or killed, open questions, and data still needed.
4. **Check the thread.** At each stage, confirm the work still answers the key question from
   stage 1. If the question has changed, say so and update the frame.
5. **Close** with the final deliverable and a one-paragraph summary of how the answer was reached.

For a checklist of what "done" looks like at each stage, read
[references/stage-checklists.md](references/stage-checklists.md).

## Quality checks

- The plan uses only the stages the question needs.
- Each stage output follows its skill's template or states the method used.
- The engagement log is updated after every stage.
- The final deliverable answers the key question from stage 1.

## Output template

```markdown
## Engagement plan: [question]
| Stage | Skills | Output | Status |
|---|---|---|---|

## Engagement log
| Stage | Decided | Hypotheses confirmed or killed | Open questions | Data needed |
|---|---|---|---|---|
```
