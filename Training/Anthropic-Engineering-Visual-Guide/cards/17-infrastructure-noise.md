# 17. Infrastructure noise in agentic coding evals

> **Source:** [Quantifying infrastructure noise in agentic coding evals](https://www.anthropic.com/research/infrastructure-noise), Anthropic Engineering, February 5, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** how much memory and CPU you give each eval container can move an agentic coding score by as much as the gap between top models, so treat resources as part of the experiment.

**Where it fits:** Module 10, Lab C (evals), right after pass@k and pass^k, and Module 3 when students compare models. New to the course.

## The picture

```mermaid
flowchart LR
    subgraph Same["Held the same"]
        M["Same model"]
        H["Same harness"]
        T["Same tasks"]
    end
    Same --> R1["1x resources<br/>strict kill limit"]
    Same --> R3["3x ceiling"]
    Same --> RU["Uncapped"]
    R1 --> O1["Infra errors 5.8%"]
    R3 --> O3["Infra errors 2.1%<br/>score change within noise"]
    RU --> OU["Infra errors 0.5%<br/>score about 6 points higher"]
    classDef warn fill:#fee2e2,stroke:#b91c1c,color:#111;
    classDef ok fill:#dcfce7,stroke:#15803d,color:#111;
    class O1 warn;
    class O3 ok;
```

## How it works

1. Anthropic's own Terminal-Bench 2.0 runs did not match the public leaderboard. Up to 6% of tasks failed because containers were killed, not because the model was wrong.
2. The cause: each task's resource spec was used as both a guaranteed minimum and a hard kill limit, so a short memory spike ended an otherwise good run.
3. They ran the same model, harness and tasks under six resource settings.
4. Up to about 3x, scores moved within noise: the tasks that crashed mostly would have failed anyway. Above that, extra resources let agents try heavier approaches, such as large installs, and scores rose.
5. On SWE-bench the effect was small (1.54 points at 5x RAM), because those tasks need fewer resources.

## Numbers worth quoting (as Anthropic reports them)

- Infra error rate: 5.8% at 1x, 0.5% uncapped.
- Uncapped resources lifted the Terminal-Bench 2.0 score by about 6 percentage points over 1x.
- A 3x ceiling cut infra errors from 5.8% to 2.1% with no significant score change.
- Their advice: treat leaderboard gaps under about 3 points with suspicion unless the eval setups are documented and matched.

## The architect's takeaway

When a vendor or a colleague says "model A beats model B by 2 points", ask for the eval configuration. For your own agent evals, set a guaranteed allocation and a separate kill limit per task, write both down, and keep them fixed when you compare.

## Teach it in 10 minutes

1. Show two leaderboard scores 2 points apart. Ask the class which model is better.
2. Draw the experiment: same model, three resource settings, three different results.
3. Ask students to add one line to their Lab C eval config that records the resources used.

## Check yourself

<details>
<summary>1. Why did more resources help only above about 3x?</summary>

Below that, the extra headroom mostly rescued runs that were failing anyway. Above it, agents could use approaches that need lots of memory, such as installing a full data stack, and solve more tasks.
</details>

<details>
<summary>2. What two numbers should each task's resource spec have?</summary>

A guaranteed allocation and a separate, higher kill limit, with the gap chosen so the scores at both ends stay within noise.
</details>
