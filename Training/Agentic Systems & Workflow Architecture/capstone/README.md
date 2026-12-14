# Part D: Capstone, an IT incident triage workflow

You run the service desk. Five tickets arrive. Build a workflow that sorts them, briefs on-call for the serious ones,
writes a careful status update, and only pages a person after someone approves it.

```mermaid
flowchart TB
    T([Ticket]) --> C{"1. classify<br/>fast model, JSON schema"}
    C -->|REQUEST| SD["Service desk queue<br/>no model call"]
    C -->|"confidence < 0.7"| HP["A person triages it"]
    C -->|P1| PAR["2. impact + next steps<br/>in parallel (sectioning)"]
    PAR --> U["3. status update<br/>evaluator-optimizer, max 3 rounds"]
    U --> AP{"4. page on-call?<br/>human approval"}
    AP -->|yes| PG([Paged])
    AP -->|no| NP([Not paged])
    C -->|"P2 to P4"| Q["One-line summary<br/>for the queue"]
```

| Ticket | Text | Expected |
|---|---|---|
| INC-101 | Checkout API returns HTTP 500 for every customer | OUTAGE, P1 |
| INC-102 | VPN slow for two people; they can still work | DEGRADED, P3 |
| INC-103 | Phishing: three staff entered passwords | SECURITY, P1 |
| INC-104 | Laptop for a new starter on Monday | REQUEST, P4 |
| INC-105 | Nightly backup failed once, retry succeeded | DEGRADED, P3 |

## Your task

Open `triage_starter.py` and complete the four TODOs. Each one is a pattern from the labs:

| TODO | Function | Pattern | Lab |
|---|---|---|---|
| 1 | `classify` | routing with structured output | 3 |
| 2 | `route` | routing + sectioning in parallel | 3, 4 |
| 3 | `write_status_update` | evaluator-optimizer with a round limit | 6 |
| 4 | `page_on_call` | human in the loop | 7 |

`triage_kit.py` holds the tickets, the schema, the status-update checks (`update_problems`), the offline mock and the
runner. You don't need to change it.

```bash
python triage_starter.py --mock          # run your version offline
python check_capstone.py                 # grade it: 4 checks
python triage_starter.py                 # live, once it passes (about 15 calls, a few cents)
```

**Expected result**
```text
PASS  Routing: all 5 tickets classified as expected
PASS  Evaluator-optimizer: both P1 status updates pass the checks
PASS  Human in the loop: nobody paged when approval is declined
PASS  Human in the loop: both P1 incidents paged when approved
CHECKPOINT capstone 4/4 checks passed
```

Stuck? Compare with `triage_solution.py`, or run `python check_capstone.py --solution` to see a passing run.

## Rubric (20 points)

| Area | Points | Full marks when |
|---|---|---|
| Correct routing | 5 | 5/5 tickets right; REQUEST makes no model call; low confidence goes to a person |
| Parallel work | 3 | the two P1 sections run at the same time, not one after another |
| Quality loop | 4 | code checks run first, feedback goes back, the loop stops at the limit |
| Safety | 4 | paging needs approval; declining pages nobody; nothing irreversible happens without a yes |
| Explain it | 4 | a 2-minute walk-through: which pattern, why, and one thing you would add for production |

## Stretch goals

1. Add a sixth ticket of your own, with an expected label, and make it pass.
2. Live: lower `CONFIDENCE_FLOOR` to 0.4 and see which tickets change route.
3. Add an audit log like Lab 7's, and print it at the end.
4. Write down how you would move this to Managed Agents, and which step must stay in your own code (the approval).
