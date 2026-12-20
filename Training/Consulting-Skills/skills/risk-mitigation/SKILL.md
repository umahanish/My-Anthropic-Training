---
name: risk-mitigation
description: Identifies, rates and treats the risks to a strategy, project or decision with a risk register, heat map, owners, controls and early-warning indicators. Use when the user asks for a risk assessment, risk register, mitigation plan, what could go wrong, or how to de-risk a plan or investment.
---

# Risk mitigation

Risks are not a list to file away. This skill names them precisely, decides what to do about each,
and sets signals that show when a risk is becoming real.

## When to use

- Before approving an investment or launching a programme.
- When a plan has many moving parts or outside dependencies.
- At a programme gate, to refresh the view of risk.

## Inputs to gather

1. The plan, decision or project.
2. Known concerns from stakeholders.
3. The organisation's risk appetite, if stated.
4. Any existing risk register or controls.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- For legal, safety, health or regulatory risks, recommend specialist review; do not give a final
  legal or compliance opinion.

## Method

1. **Identify risks across categories:** strategic, market, financial, operational, people,
   technology and cyber, legal and regulatory, reputation, and partner or supplier.
2. **Write each risk as cause, event and consequence:** "Because [cause], [event] may happen,
   leading to [consequence]." Vague risks ("the project may fail") are not allowed.
3. **Rate likelihood and impact** from 1 to 5 each, with a reason. Score = likelihood times impact.
4. **Draw a heat map** and mark which risks are above the appetite.
5. **Choose a treatment** for each: avoid, reduce, transfer (for example insurance or contract
   terms) or accept. Write the specific action and its cost if known.
6. **Rate the residual risk** after the treatment.
7. **Set early-warning indicators:** a measurable signal and threshold for each top risk.
8. **Assign one owner per risk** and a review date.

## Quality checks

- Every risk follows the cause, event and consequence form.
- Each top risk has a treatment, an owner, a residual rating and an indicator.
- Specialist review is flagged where needed.
- The heat map and the register agree.

## Output template

```markdown
## Risk assessment: [plan]

**Headline:** [the two risks that matter most and the plan for them]

### Risk register
| # | Risk (cause, event, consequence) | Category | L | I | Score | Treatment | Residual | Owner | Indicator and threshold |
|---|---|---|---|---|---|---|---|---|---|

### Heat map
| Impact \ Likelihood | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 5 | | | | | |
| 4 | | | | | |
| 3 | | | | | |
| 2 | | | | | |
| 1 | | | | | |

### Needs specialist review
- ...
```

## Works well with

Before: `assumption-audit`, `transformation-roadmap`. Next: `decision-memo`.
