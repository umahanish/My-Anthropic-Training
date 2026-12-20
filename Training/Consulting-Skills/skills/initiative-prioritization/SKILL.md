---
name: initiative-prioritization
description: Ranks a list of initiatives, projects or ideas by value, effort, risk and strategic fit using transparent weighted scoring, and turns the ranking into a realistic sequence within capacity. Use when the user has too many initiatives, needs to choose what to do first, build a backlog, or justify priorities to leadership.
---

# Initiative prioritization

When everything is a priority, nothing is. This skill scores initiatives in the open so the
ranking can be challenged, then fits the top ones to the capacity the team really has.

## When to use

- A long list of ideas or projects after a strategy or diagnostic.
- Budget or delivery capacity is limited.
- Leaders disagree on what should come first.

## Inputs to gather

1. The list of initiatives with a one-line description each.
2. Estimated value (financial or other), effort or cost, time to deliver and risk.
3. Dependencies between initiatives.
4. Available capacity (people, budget, change capacity of the business).

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Agree the scoring criteria and weights before scoring, so nobody fits the scores to a favourite.

## Method

1. **Clean the list.** Merge duplicates, split items that bundle two things, and remove anything
   that is already committed or mandatory (list those separately as "must do").
2. **Agree criteria and weights,** for example value 40, strategic fit 20, effort 20 (inverse),
   risk 20 (inverse). Define what 1, 3 and 5 mean for each.
3. **Score each initiative** with a short reason per score. Compute weighted scores and rank.
4. **Plot value against effort** to name quick wins (high value, low effort), big bets, fill-ins
   and items to drop.
5. **Apply dependencies.** Move enablers ahead of the items that need them.
6. **Fit to capacity.** Fill the capacity in rank order, respecting dependencies, and show the cut
   line. Everything below it is "not now", not "never".
7. **Run a quick sensitivity:** change the weights a little and check whether the top five change.
   If they do, say so.

## Quality checks

- Mandatory work is shown separately and counted against capacity.
- Criteria definitions make scores repeatable by someone else.
- Dependencies are respected in the sequence.
- The cut line matches stated capacity.

## Output template

```markdown
## Initiative prioritization: [programme]

**Top priorities:** [three names and why, in two sentences]

### Must do (outside the ranking)
- ...

### Scoring (weights: value 40, fit 20, effort 20, risk 20)
| Rank | Initiative | Value | Fit | Effort | Risk | Weighted | Quadrant |
|---|---|---|---|---|---|---|---|

### Sequence within capacity
| Wave | Initiatives | Capacity used | Depends on |
|---|---|---|---|
| Below the cut line | | | |

**Sensitivity:** [does the top five hold when weights change?]
```

## Works well with

Before: `portfolio-review`, `strategic-options`. Next: `transformation-roadmap`.
