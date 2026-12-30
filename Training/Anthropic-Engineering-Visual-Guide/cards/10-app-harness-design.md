# 10. Harness design for long-running app development: planner, generator, evaluator

> **Source:** [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps), Anthropic Engineering, March 24, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** split building from judging. A planner writes the spec, a generator builds, and a separate skeptical evaluator tests the running app, because agents grade their own work too kindly.

**Where it fits:** Module 8, after evaluator-optimizer (Lab 6) and card 09. It is the same pattern at the scale of a whole application. New to the course.

## The picture

```mermaid
flowchart LR
    U["Short prompt"] --> PL["Planner<br/>writes the product spec"]
    PL --> SC{"Sprint contract<br/>what counts as done,<br/>how it will be checked"}
    SC -->|"agreed"| GE["Generator<br/>builds the sprint"]
    GE --> EV["Evaluator<br/>drives the live app with Playwright,<br/>scores against hard thresholds"]
    EV -->|"fails: detailed feedback"| GE
    EV -->|"passes"| NX["Next sprint"]
    NX --> SC
    classDef judge fill:#fee2e2,stroke:#b91c1c,color:#111;
    classDef build fill:#dbeafe,stroke:#1d4ed8,color:#111;
    class EV judge;
    class GE build;
```

## How it works

1. **The problem:** on long tasks, agents lose the thread as context fills, and they praise mediocre work they wrote themselves.
2. **A separate judge.** An evaluator agent, tuned to be skeptical and calibrated with examples, is easier to steer than self-criticism.
3. **Grading criteria for design work** weighted originality and design quality, to push past generic-looking output.
4. **Sprint contracts.** Before each sprint, the generator proposes how "done" will be checked and the evaluator agrees or pushes back. The agents talk through files.
5. **Simplify as models improve.** With a newer model the author dropped sprints and context resets, kept the planner, and ran the evaluator once at the end. Remove one harness part at a time to see which ones still carry weight.

## Numbers worth quoting (as Anthropic reports them)

- A retro game maker: a single agent took 20 minutes and $9 and the game logic did not work; the full harness took 6 hours and $200 and the game worked.
- One sprint contract alone had 27 criteria.
- A browser audio workstation built with the simplified harness took about 4 hours and $124.70.

## The architect's takeaway

Every part of a harness encodes a guess about what the model cannot do alone. Those guesses expire. Budget time each model upgrade to delete harness code, and keep the evaluator only where the task is still beyond what the model reliably does by itself.

## Teach it in 10 minutes

1. Ask: "Would you let a developer approve their own pull request?" Then draw the generator and evaluator as two people.
2. Add the sprint contract and ask what it replaces in a human team (acceptance criteria agreed before coding).
3. Show the $9 versus $200 numbers and ask when the higher cost is worth it.

## Check yourself

<details>
<summary>1. Why does the evaluator test the running app instead of reading the code?</summary>

Because the goal is a working product. Clicking through the live app finds broken features that look fine in the code.
</details>

<details>
<summary>2. What did the author remove when the model improved, and why?</summary>

The sprint structure and context resets, and the evaluator moved to one pass at the end. The newer model no longer needed them, so they only added cost.
</details>
