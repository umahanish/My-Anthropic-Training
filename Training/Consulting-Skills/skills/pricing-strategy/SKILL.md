---
name: pricing-strategy
description: Reviews and designs pricing using value, cost and competitor reference points, finds price leakage, and models the volume needed to break even on a price change. Use when the user asks how to price a product or service, whether to raise or cut prices, how to reprice contracts, or why margins leak through discounts.
---

# Pricing strategy

Price is the fastest lever on profit and the one most often set by habit. This skill grounds a
price in value, checks it against cost and competitors, and shows the trade-off before anyone
changes it.

## When to use

- Launching a new product or service.
- Margin is falling and costs have risen faster than prices.
- Contracts have not been reviewed in years, or discounts are given without rules.

## Inputs to gather

1. Current list prices, actual (net) prices and discounts, by customer or contract if possible.
2. Unit costs (variable and fixed) and current margin.
3. Competitor prices and what customers compare the offer with.
4. What customers value most and how they buy.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Never suggest agreeing prices with competitors or sharing price plans with them. That is
  illegal in most countries.

## Method

1. **Set the three reference points:** the cost floor (variable cost plus a fair share of fixed
   cost), the competitor reference (the price of the customer's next best alternative), and the
   value ceiling (the economic value to the customer of the difference).
2. **Place today's price** between the floor and the ceiling and say how much value is left on
   the table.
3. **Build a price waterfall** from list price to pocket price: every discount, rebate, free
   service and payment term. Show where the money leaks.
4. **Look at the spread.** Compare net prices for similar customers. A wide spread with no reason
   is a sign of weak price discipline.
5. **Model the change.** For a proposed price change, compute the volume change that keeps profit
   the same: break-even volume change = -price change / (contribution margin % + price change),
   with all values as fractions. Show it for two or three price moves.
6. **Choose a pricing model** that fits value (per unit, per outcome, tiered, subscription,
   value-based contract) and say why.
7. **Plan the rollout:** which customers first, how to communicate, guardrails for discounts and
   who approves exceptions.

## Quality checks

- Floor, reference and ceiling are each supported by data or marked as assumptions.
- The break-even calculation is shown with its formula and inputs.
- Discount rules have an owner and an approval threshold.
- No step suggests coordination with competitors.

## Output template

```markdown
## Pricing strategy: [product or contract set]

**Recommendation:** [price move, model and rollout in two sentences]

### Reference points
| Point | Value | Basis |
|---|---|---|
| Cost floor | | |
| Competitor reference | | |
| Value ceiling | | |
| Today's price | | |

### Price waterfall (list to pocket)
| Step | Amount | % of list |
|---|---|---|

### Break-even volume for price changes
| Price change | Contribution margin | Volume change that keeps profit flat |
|---|---|---|

### Rollout and guardrails
- ...
```

## Works well with

Before: `customer-segmentation`, `competitive-intelligence`. Next: `business-case`.
