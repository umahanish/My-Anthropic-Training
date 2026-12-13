---
name: contract-review
description: Review a vendor contract or the contract register for renewal risk. Use when asked about renewal dates, notice deadlines, auto-renewal or which contracts need action.
---

# Contract review

Use the register in `data/contracts.csv` and the helpers in `contract_alerts.py`.

For each contract asked about, report:
- Vendor and service
- End date and days left (use `days_until`)
- Notice window and the last day to give notice
- Status: **Act now** (inside the notice window), **Plan** (within 30 days of the window), or **OK**
- Owner to contact

Rules:
- Work out dates with the code, not in your head. Run `python report.py --today YYYY-MM-DD` when useful.
- Flag any contract over 100,000 a year as high value.
- Finish with a one-line summary: how many need action, and the nearest deadline.
