---
name: war-gaming
description: Runs a structured competitive war game that simulates how competitors, customers and other players respond to a planned move over several rounds, and tests which strategy is most robust. Use when the user asks how competitors will react, wants to simulate a market move, test a strategy under pressure, or run a war game or scenario exercise.
---

# War-gaming

A strategy that works only if competitors stay still is not a strategy. This skill plays out moves
and counter-moves so the team sees the reactions before the market does.

## When to use

- Before a major launch, price change, market entry or acquisition.
- When a new entrant or disruptor changes the market.
- To train a leadership team to think from the competitor's side.

## Inputs to gather

1. The planned move and its goal.
2. The players to simulate (competitors, key customers, suppliers, regulators), at most five.
3. What is known about each player: goals, resources, constraints, past behaviour.
4. The number of rounds (two or three is usual) and the time each round represents.

## Ground rules

- Use only facts the user gave or shared sources contain. Label everything else as an assumption.
- Never invent figures, quotes or sources. Leave a marked placeholder such as `[to confirm]`.
- Make clear that player moves are simulations, not predictions. Base them on each player's stated
  goals and past behaviour.

## Method

1. **Build a player card** for each player: goals, strengths, constraints, likely decision makers'
   priorities and past moves.
2. **Round 1:** the user's business makes its planned move. Each player responds in character,
   with its reasoning and the action it would take.
3. **Assess round 1:** the effect on market share, prices, margin and customer behaviour, in
   ranges, with assumptions stated.
4. **Round 2 and 3:** the user's business adjusts; players respond again. Note escalation, such as
   price wars, and where it stops.
5. **Test alternatives.** Replay round 1 with one or two other strategies and compare outcomes.
6. **Extract lessons:** the most dangerous response, the strategy that holds up best across
   responses, pre-emptive moves, and signals to watch.

## Quality checks

- Each player acts from its own goals, not from what would suit the user's business.
- At least one alternative strategy is tested against the same responses.
- Outcomes are given as ranges with stated assumptions.
- The output ends with concrete pre-emptive moves and signals.

## Output template

```markdown
## War game: [move]

**Most robust strategy:** [name and one sentence why]

### Player cards
| Player | Goals | Strengths | Constraints | Past behaviour |
|---|---|---|---|---|

### Rounds
| Round | Our move | [Player A] | [Player B] | Effect on share, price, margin |
|---|---|---|---|---|

### Strategies compared
| Strategy | Worst plausible response | Outcome range | Robustness |
|---|---|---|---|

### Lessons
- Most dangerous response: ...
- Pre-emptive moves: ...
- Signals to watch: ...
```

## Works well with

Before: `competitive-intelligence`, `strategic-options`. Next: `risk-mitigation`, `decision-memo`.
