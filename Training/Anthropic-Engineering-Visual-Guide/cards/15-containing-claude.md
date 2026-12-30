# 15. Containing Claude across products: cap the blast radius

> **Source:** [How we contain Claude across products](https://www.anthropic.com/research/how-we-contain-claude), Anthropic Engineering, May 25, 2026.
> The text below is our own short summary for the course. Read the original for the details.

**In one line:** you can supervise what an agent does or contain what it is able to do; approvals and classifiers will always miss something, so put hard limits in the environment first.

**Where it fits:** Module 10, as the closing picture for the guardrails section, after cards 13 and 14. Module 9 can reuse the three isolation patterns in its deployment design. New to the course.

## The picture

```mermaid
flowchart TB
    subgraph Risks["Where risk comes from"]
        R1["User misuse"]
        R2["Model goes around a limit"]
        R3["Outside attacker<br/>prompt injection"]
    end
    subgraph Layers["Where you defend"]
        L1["Environment<br/>hard limits: files, network, credentials"]
        L2["Model<br/>prompts, classifiers, training"]
        L3["External content<br/>MCP servers, plugins, web results"]
    end
    Risks --> Layers
    L1 --> P1["claude.ai<br/>short-lived gVisor container on the server"]
    L1 --> P2["Claude Code<br/>OS sandbox, network off by default,<br/>human in the loop"]
    L1 --> P3["Claude Cowork<br/>local VM with its own kernel,<br/>credentials stay on the host"]
    classDef hard fill:#dcfce7,stroke:#15803d,color:#111;
    classDef soft fill:#fef3c7,stroke:#b45309,color:#111;
    class L1 hard;
    class L2,L3 soft;
```

## How it works

1. **Risk = chance x damage.** Safeguards lower the chance; growing agent access raises the possible damage. The goal is to cap the damage.
2. **Three sources of risk** (user, model, attacker) and **three places to defend** (environment, model, external content). Only the environment gives guarantees; the model layer shapes tendencies.
3. **Match isolation to the user.** The less a user can judge the agent's actions, the stronger the isolation should be: server containers for chat, an OS sandbox for developers, a full VM for knowledge workers.
4. **Lessons from things that slipped through:** project settings read before the user trusted the folder; an allowed company domain used to upload data to an attacker's account; a VM that hid activity from endpoint security tools. Each was fixed in the environment, not the prompt.
5. **Inspect what comes back.** Tools can change after approval and trusted tools can return injected text, so tool results are checked by a proxy before they reach the model.

## Numbers worth quoting (as Anthropic reports them)

- On a red-team benchmark, attacks on Claude Opus 4.7 succeeded about 0.1% of the time on one try, and about 5 to 6% after 100 adaptive tries.
- Auto mode caught about 83% of overeager actions, so about 17% got through (see card 14).
- In one red-team test, a phished user's prompt led Claude to send out cloud credentials in 24 of 25 retries; only network and file limits could stop it.

## The architect's takeaway

Write your agent security design from the outside in: what can the environment reach, then what the model is told, then how you check incoming content. Prefer standard isolation tools over custom security components; the article reports the standard ones held up better.

## Teach it in 10 minutes

1. Draw the 3 x 3 grid of risk sources and defence layers. Ask students to place a prompt injection in a web page on it.
2. Ask which layer can actually stop credentials leaving the machine. Only the environment.
3. Show the three products and ask the class to pick an isolation pattern for their own company's internal agent.

## Check yourself

<details>
<summary>1. Why is "the model refused in testing" not enough?</summary>

Because model behaviour is probabilistic. Even a 0.1% success rate per attempt adds up across many attempts, as the 5 to 6% after 100 tries shows. A hard limit does not depend on the odds.
</details>

<details>
<summary>2. Why did Anthropic accept only the VM's own session token at its proxy?</summary>

Because an allowed domain was abused to upload files to an attacker's account. Checking whose token is used closes that path even when the domain is allowed.
</details>
