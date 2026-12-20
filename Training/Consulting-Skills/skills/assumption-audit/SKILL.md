---
name: assumption-audit
description: Finds the hidden assumptions behind a plan, forecast, business case or recommendation, rates each by confidence and impact, and designs the cheapest test for the risky ones. Use when the user asks to stress-test, red-team, sanity-check or challenge a plan, or before a major investment decision.
---

# Assumption audit

Every plan rests on beliefs that might be wrong. This skill makes those beliefs visible, ranks
them, and says how to test the dangerous ones before money is committed.

## When to use

- Before a board paper, investment decision or launch.
- When a forecast looks too good, or when a team is very confident.
- After a situation assessment, to check the frame before deep analysis.

## Inputs to gather

1. The plan, forecast or recommendation in its current form.
2. The numbers it depends on (growth, prices, costs, timing, adoption).
3. Who wrote it and what evidence they used.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Challenge the plan, not the people who wrote it. Keep the tone constructive.

## Method

1. **Extract assumptions.** Read the plan line by line and write every belief it needs to be
   true, including unstated ones. Check these categories: customers will buy, at this price,
   in this volume, at this cost, on this timeline, competitors will react this way, we have the
   capability, regulation allows it.
2. **Rewrite each as a testable statement** with a number where possible ("At least 30% of
   chilled volume moves to us in year one").
3. **Rate each one** on confidence (High: evidence in hand, Medium: partial evidence, Low:
   belief only) and on impact if wrong (High, Medium, Low).
4. **Plot them** on a 2x2 of confidence against impact. Low confidence and high impact are the
   "leap of faith" assumptions.
5. **Design a test for each leap of faith:** the cheapest, fastest way to get evidence, the
   result that would confirm it, and the result that would kill or change the plan.
6. **Run a pre-mortem.** Imagine the plan failed in two years. Write the three most likely
   reasons and check they are covered by an assumption above.
7. **Recommend** whether to proceed, proceed with conditions, or test first.

## Quality checks

- Unstated assumptions are included, not only the ones written in the plan.
- Each assumption is specific enough that someone could prove it false.
- Every leap-of-faith assumption has a test with a kill criterion.
- The recommendation follows from the ratings.

## Output template

```markdown
## Assumption audit: [plan name]

**Verdict:** [Proceed / Proceed with conditions / Test first], because [one sentence]

### Assumption register
| # | Assumption (testable) | Category | Confidence | Impact if wrong | Evidence today |
|---|---|---|---|---|---|

### Leap-of-faith assumptions
| # | Cheapest test | Time and cost | Confirms if | Kills or changes plan if |
|---|---|---|---|---|

### Pre-mortem: why this could fail
1. ...

### Conditions before committing
- ...
```

## Works well with

Before: `situation-assessment` or `business-case`. Next: `risk-mitigation`.
