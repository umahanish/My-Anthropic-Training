---
name: competitive-intelligence
description: Profiles competitors from public and user-supplied evidence, compares them on the factors customers value, and predicts their likely moves. Use when the user asks about competitors, a new entrant, competitive positioning, a battlecard, or how a rival might respond to a decision.
---

# Competitive intelligence

Understand rivals well enough to predict them. The output is a fair comparison, grounded in
evidence, with a view on what each competitor is likely to do next.

## When to use

- A new entrant or a rival's move is worrying leadership.
- Before setting prices, launching a product or entering a market.
- To prepare sales battlecards or a board briefing on the competition.

## Inputs to gather

1. The competitors to cover (ask the user to name them; suggest at most five).
2. The customer segment the comparison is for.
3. Evidence: websites, annual reports, pricing pages, win/loss notes, customer feedback.
4. The user's own offer, to compare against.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Use only public or properly obtained information. Do not suggest pretexting, scraping behind
  logins or approaching a rival's staff for confidential data.

## Method

1. **Pick the comparison factors** customers actually use to choose (price, reliability, speed,
   coverage, service, technology). Weight them, with the weights summing to 100.
2. **Profile each competitor:** who they target, their offer, business model, scale, recent moves,
   and stated strategy. Note the source and date of each fact.
3. **Score each competitor and the user's business** on every factor from 1 to 5, with a one-line
   reason. Compute weighted scores.
4. **Work out each competitor's likely strategy** from what they do, not only what they say:
   where they invest, which customers they chase, how they price.
5. **Predict reactions.** For the user's planned move, describe each competitor's most likely
   response, its probability (High, Medium, Low) and the signal that would show it is coming.
6. **Name the advantage gaps:** where the user leads, where it trails, and which gaps matter most
   to the target segment.

## Quality checks

- Each fact has a source and date, and older facts are flagged as possibly stale.
- Scores are explained, not just listed.
- The user's own business is scored as critically as the competitors.
- Predicted moves come with an early-warning signal.

## Output template

```markdown
## Competitive intelligence: [segment]

**Headline:** [one sentence on the competitive position]

### Comparison
| Factor (weight) | [Us] | [Rival A] | [Rival B] |
|---|---|---|---|
| Weighted score | | | |

### Competitor profiles
**[Rival A]:** target, offer, model, scale, recent moves, likely strategy (sources: ...)

### Likely reactions to [our move]
| Competitor | Most likely response | Probability | Early-warning signal |
|---|---|---|---|

### Where we lead and trail
- Lead: ...
- Trail: ...
- Gap that matters most: ...
```

## Works well with

Before: `market-mapping`. Next: `war-gaming`, `pricing-strategy`.
