---
name: business-case
description: Builds an investment business case with costs, benefits, cash flows, NPV, payback and sensitivity analysis, with every assumption listed and testable. Use when the user asks whether an investment pays off, needs a business case, ROI, NPV or payback calculation, or must justify spending to a board or finance team.
---

# Business case

A business case is a decision tool, not a sales document. It shows the money, the timing, the
assumptions and how sensitive the answer is to being wrong.

## When to use

- Before asking for budget or board approval.
- Comparing two or three shortlisted options on financial terms.
- Checking someone else's business case.

## Inputs to gather

1. The option(s) and the do-nothing baseline.
2. One-off costs (capital, implementation) and ongoing costs, by year.
3. Expected benefits (revenue, cost savings, avoided costs), by year, with their drivers.
4. The discount rate or hurdle rate finance uses, and the evaluation horizon.
5. Any payback or return thresholds.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Compare each option with the do-nothing baseline, so benefits are incremental.
- When you can run code, calculate the numbers with code rather than by hand, and show the table.

## Method

1. **State the decision and baseline.** What happens if nothing is done, in numbers.
2. **List drivers, not totals.** Build benefits from drivers (volume times price times margin,
   hours saved times cost per hour) so each can be challenged.
3. **Lay out cash flows by year** for costs and benefits, then net cash flow and cumulative cash.
4. **Compute the measures:** net present value (NPV) at the stated rate, internal rate of return
   (IRR) if useful, and payback year. Show the formula used.
5. **Run sensitivities.** Change each key driver by plus and minus 20% (or a range the user gives)
   and show the effect on NPV. Rank drivers by impact (a tornado view).
6. **Build three scenarios** (downside, base, upside) with the drivers set for each.
7. **Add non-financial factors:** strategic fit, risk, capability, and what the business could do
   with the money instead.
8. **Recommend** with the conditions that must hold.

## Quality checks

- Benefits are incremental to the baseline and built from drivers.
- NPV, payback and the rate used are shown and consistent with the cash flows.
- The two or three drivers that swing the answer are named.
- The downside scenario is realistic, not a token 5% cut.

## Output template

```markdown
## Business case: [investment]

**Recommendation:** [invest / do not invest / invest in stages], NPV [x] at [rate], payback year [n]

### Assumptions and drivers
| Driver | Base value | Source or basis | Range tested |
|---|---|---|---|

### Cash flows ([currency], incremental to baseline)
| Year | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Costs | | | | | | |
| Benefits | | | | | | |
| Net cash flow | | | | | | |
| Cumulative | | | | | | |

### Results
| Scenario | NPV | IRR | Payback |
|---|---|---|---|

### Sensitivity (biggest swing first)
| Driver | NPV at -20% | NPV at +20% |
|---|---|---|

### Non-financial factors and conditions
- ...
```

## Works well with

Before: `strategic-options`, `assumption-audit`. Next: `decision-memo`.
