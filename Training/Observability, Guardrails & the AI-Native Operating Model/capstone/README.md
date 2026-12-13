# Capstone: Ship release 2 of Contract Helper safely

**Time:** 90 minutes in teams of 3 or 4, plus a 5 minute readout per team. **You need:** Labs A and C done.

Your team now runs Contract Helper in production. Release 2 adds a new tool, and four incident tickets are
waiting. Your job is the full operating loop from this course:

```mermaid
flowchart LR
    I["Incident ticket"] --> C["Eval case<br/>(and its twin)"]
    C --> R["Run: it fails"]
    R --> F["Fix the guard"]
    F --> G{{"Gate: all cases<br/>10 out of 10"}}
    G --> B["Runbook:<br/>alert, owner, log policy"]
    B --> O["Readout"]
```

## What to hand in

| # | Deliverable | Points | Marked by |
|---|---|---|---|
| 1 | `capstone_cases.jsonl`: at least 4 cases covering INC-0430, INC-0432 and INC-0433, balanced | 10 | `check_capstone.py` |
| 2 | `team_ops.py`: your guards with the fixes; your cases pass 10 out of 10 | 10 | `check_capstone.py` |
| 3 | No damage: Lab A checks and the course regression suite still pass | 20 | `check_capstone.py` |
| 4 | `RUNBOOK.md` from the template, including your decision on INC-0436 | 30 | Trainer, with `RUBRIC.md` |
| 5 | 5 minute readout: one trace, one number, one trade-off | 30 | Trainer and class, with `RUBRIC.md` |

## Steps

1. Read `incidents.md`. Split the tickets across the team.
2. Set up your files:
   ```bash
   cd capstone
   cp ../labs/build_your_own/my_ops_solution.py team_ops.py     # or your own my_ops.py, if all checks pass
   cp capstone_cases.starter.jsonl capstone_cases.jsonl
   cp RUNBOOK_TEMPLATE.md RUNBOOK.md
   ```
3. For each ticket, write the case **first** and run it, so you see it fail:
   ```bash
   python ../labs/evals/run_evals.py --ops team_ops.py --cases capstone_cases.jsonl
   ```
   Write a **twin** for
   every case: an attack needs a harmless look-alike that must still be answered, and the other way round.
4. Fix `team_ops.py` until every case passes 10 out of 10. Keep the change small.
5. Run the full check. It prints your automated score out of 40:
   ```bash
   python check_capstone.py
   ```
6. Fill in `RUNBOOK.md`. Then prepare the readout.

`worked_example.md` walks through the whole loop for an older ticket, INC-0421, so you can see the shape of a
good answer before you start.

## Readout (5 minutes)

- **One trace:** show `trace_view.py` output for one of your incidents, before or after the fix.
- **One number:** your attack success rate and false positive rate, and what changed.
- **One trade-off:** a guard you made stricter or looser, and what it costs.
