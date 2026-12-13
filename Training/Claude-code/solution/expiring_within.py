"""Reference answer for the Lab 9 project (spec in SPEC.md).

run_all_checks.py appends everything below the marker line to the lab's contracts.py.
"""
from datetime import date

from contract_alerts import days_until
from contracts import Contract

# --- append below ---


def expiring_within(contracts: list[Contract], days: int, today: date) -> list[Contract]:
    """Contracts ending within the next `days` days (0 = today), nearest first."""
    if days < 0:
        raise ValueError("days must be 0 or more")
    hits = [c for c in contracts if 0 <= days_until(c.end_date, today) <= days]
    return sorted(hits, key=lambda c: (c.end_date, c.vendor))
