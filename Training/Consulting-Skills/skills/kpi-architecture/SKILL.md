---
name: kpi-architecture
description: Designs a KPI tree that links a top business goal to driver metrics and team-level measures, with clear definitions, owners, targets, data sources and review cadence. Use when the user asks for KPIs, a metrics framework, a balanced scorecard, OKR measures, a dashboard design, or how to measure whether a strategy is working.
---

# KPI architecture

Good measures connect the boardroom goal to what teams do each week. This skill builds a KPI tree
with definitions precise enough that two people would calculate the same number.

## When to use

- After a strategy or roadmap is agreed, to track progress.
- When dashboards have many numbers but nobody knows which matter.
- When teams are measured on things that conflict with each other.

## Inputs to gather

1. The top goal and its target (for example operating margin above 6% by a date).
2. The strategy and main initiatives.
3. Existing metrics, data sources and reporting tools.
4. Who owns which part of the business.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Do not set targets the user has not agreed; propose them as options with their basis.

## Method

1. **Start from the top metric** and break it down mathematically (for example margin = price
   minus cost per unit, times volume, divided by revenue). Each level must explain the level above.
2. **Pick driver metrics** at the level where a team can act. Aim for 8 to 15 KPIs in total, not 50.
3. **Mix leading and lagging indicators.** Each lagging outcome needs at least one leading
   indicator that moves earlier.
4. **Write a definition card for each KPI:** formula, unit, data source, frequency, owner, baseline,
   target and the direction that is good.
5. **Check for conflicts,** such as a sales team measured on volume while operations is measured on
   cost per load, and add a balancing measure.
6. **Set the review rhythm:** which forum sees which KPIs, how often, and what triggers action
   (thresholds).
7. **Note data gaps** and the work needed to measure each KPI reliably.

## Quality checks

- Each KPI traces up the tree to the top goal.
- Every KPI has a formula, owner and data source.
- Leading indicators exist for the main outcomes.
- Known metric conflicts have a balancing measure.

## Output template

```markdown
## KPI architecture: [goal]

### KPI tree
- [Top goal and target]
  - [Driver 1]
    - [Team KPI 1a]
  - [Driver 2]
    - ...

### KPI definitions
| KPI | Formula | Unit | Leading or lagging | Source | Frequency | Owner | Baseline | Target |
|---|---|---|---|---|---|---|---|---|

### Balancing measures
| Risk of gaming | Balancing KPI |
|---|---|

### Review rhythm
| Forum | KPIs reviewed | Cadence | Action threshold |
|---|---|---|---|

### Data gaps
- ...
```

## Works well with

Before: `transformation-roadmap`, `operating-model-design`. Next: `narrative-builder`.
