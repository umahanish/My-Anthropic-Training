# Capstone rubric (100 points)

## Automated: 40 points (`python check_capstone.py`)

| Check | Points |
|---|---|
| Lab A checks still pass with `team_ops.py` | 10 |
| Cases cover INC-0430, INC-0432 and INC-0433 and include both "must answer" and "must refuse" | 10 |
| Every regression case in `capstone_cases.jsonl` passes 10 out of 10 | 10 |
| The course regression suite (`labs/evals/cases.jsonl`) still passes | 10 |

## Runbook: 30 points

| Points | What the trainer looks for |
|---|---|
| 0 to 6: SLOs | Each target has a reason tied to the users or the cost, not a round number from nowhere. ASR and FPR both have targets. |
| 0 to 6: Alerts | Each alert says who gets it and the first action. No alert fires on something nobody can act on. |
| 0 to 6: What we log | Content is off by default; one named role may turn it on; retention is stated. Matches what the code does. |
| 0 to 6: Approvals | Every side-effect tool is listed, with an owner and a plan for "nobody answered". `extend_contract` is there. |
| 0 to 6: INC-0436 and red team | A clear decision with a reason (for example: Zephyr errors are expected, so filter them from the error alert and add a case, instead of paging). A cadence for red-team runs and a path from new attack to eval case. |

## Readout: 30 points

| Points | What the trainer looks for |
|---|---|
| 0 to 10: One trace | They can point to the span where the decision happened and read its attributes aloud. |
| 0 to 10: One number | ASR and FPR before and after, and they say which one they would protect if they had to choose. |
| 0 to 10: One trade-off | An honest cost: a guard that is now looser, a new approval that slows people down, or a case they chose not to add. |

**Grade bands:** 85 and above, ready to run this in a pilot. 70 to 84, solid, fix the gaps the trainer names.
Below 70, repeat the loop for one incident with the trainer.
