# Spec: contracts expiring within N days

## Goal
List every contract whose end date falls within the next N days, so the IT manager sees upcoming renewals in one call.

## Function
`expiring_within(contracts: list[Contract], days: int, today: date) -> list[Contract]` in `contracts.py`.

## Behaviour
- Include a contract when `0 <= days_until(end_date, today) <= days`.
- A contract ending today is included (0 days). A contract that already ended is not.
- Sorted by end date, nearest first; ties sorted by vendor name.
- `days` must be 0 or more; a negative value raises `ValueError`.
- An empty list returns an empty list.

## Out of scope
Notice windows (that is `needs_renewal_notice`), currency, time zones.

## Tests
One test per bullet under Behaviour.
