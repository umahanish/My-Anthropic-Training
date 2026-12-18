# 19. Migrating the Messages API to Rust: production as the test oracle

> **Source:** [Migrating our Messages API to Rust](https://www.anthropic.com/research/migrating-api-to-rust), Anthropic Engineering, November 25, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** Claude wrote the new Rust core in about a week; the real work was proving it behaved the same, which Anthropic did by replaying live traffic through both versions and comparing privacy-safe fingerprints of every difference.

**Where it fits:** Module 9, as a migration case study, and Module 10, as an example of verification loops with humans in charge. New to the course.

## The picture

```mermaid
flowchart TD
    LIVE["Live request"] --> MOD["Model runs once"]
    MOD --> PY["Python API<br/>serves the customer"]
    MOD -->|"same output replayed"| RS["Rust API<br/>shadow, result discarded"]
    PY & RS --> CMP["Compare"]
    CMP -->|"difference"| FP["Fingerprint<br/>pipeline step, byte position, lengths<br/>no customer text"]
    FP --> INNER["Inner loop: agents in sandboxes<br/>guess cause, reproduce, fix in seconds"]
    INNER --> PR["Engineer reviews the pull request"]
    PR --> DEP["Deploy"]
    DEP -->|"did the fingerprint disappear?"| CMP
    PR --> MEM["Memory loop: corrections become<br/>rules, tests, lints, merge checks"]
    MEM -.-> INNER
    classDef human fill:#fde2cc,stroke:#c2410c,color:#111;
    class PR human;
```

## How it works

1. **Why:** the Python service carried heavy per-request overhead as traffic grew. A partial Rust rewrite of output parsing helped a little, but data crossed between the languages too often, so the team rewrote the core.
2. **Tests were not enough.** About 700 integration tests were tied to the old code, and an audit found more than 100 weakened assertions.
3. **Shadow traffic.** The model ran once per request and its output was replayed into both versions, so randomness and double billing did not skew the comparison.
4. **Fingerprints, not text.** Each difference was recorded by where it happened and its size, never the customer's content. Grouping fingerprints separated distinct bugs.
5. **Three loops:** agents fix fast in sandboxes; engineers review and watch production; corrections become rules and checks so later agents do not repeat mistakes. Human review caught one fix that only looked correct.

## Numbers worth quoting (as Anthropic reports them)

- About 70% less CPU and over 80% less memory per request, and about 20% lower median time to first token.
- The share of shadowed requests whose inputs matched rose from about 24% to 99.6%, with no downtime.
- API traffic grew roughly 1,800 times from early 2024 to autumn 2026.

## The architect's takeaway

When agents can write code faster than people can check it, verification is the bottleneck. Plan migrations around the oracle first: what will prove "same behaviour", how will you see differences without seeing private data, and how will each human correction be turned into an automatic check.

## Teach it in 10 minutes

1. Ask: "Claude can rewrite your core service in a week. What would stop you shipping it on Monday?" Collect answers; they are all about proof.
2. Draw the shadow-traffic half of the diagram, then add the three loops.
3. Ask students to name the fingerprint fields they would use for one of their own services.

## Check yourself

<details>
<summary>1. Why run the model once and replay its output, instead of calling it twice?</summary>

Model output varies between calls. Replaying one output to both versions means any difference comes from the API code, not the model, and the customer is billed once.
</details>

<details>
<summary>2. What turns a one-off human correction into lasting value?</summary>

The memory loop: each correction becomes a rule, a failing test, a lint or a merge check that every later agent run must pass.
</details>
