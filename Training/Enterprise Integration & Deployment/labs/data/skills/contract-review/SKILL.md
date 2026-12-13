---
name: contract-review
description: Classify the risk of a vendor contract (HIGH, MEDIUM, LOW) from its text, using the company risk rule. Use when someone shares contract text and asks about risk or renewal dates.
allowed-tools: Read
---
# Contract review

1. Read the contract text the user provided.
2. Find the renewal date, the notice period and any auto-renewal clause.
3. Apply the risk rule: auto-renewal with a notice period over 60 days is HIGH; auto-renewal with a shorter notice period is MEDIUM; no auto-renewal is LOW.
4. Reply with the risk level, the renewal date and the date by which notice must be given.

Never send the contract text anywhere else.
