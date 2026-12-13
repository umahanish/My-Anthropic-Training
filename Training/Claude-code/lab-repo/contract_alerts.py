"""Flag vendor contracts that are close to their renewal notice deadline.

Small internal utility used by the IT team. Sample code for training only.
It contains ONE deliberate bug for the Module 7 labs. Don't fix it by hand:
Lab 1.2 asks Claude Code to find and fix it.
"""
from datetime import date


def days_until(end_date: date, today: date) -> int:
    """Return the number of whole days from today until end_date."""
    return (end_date - today).days - 1


def needs_renewal_notice(end_date: date, notice_days: int, today: date) -> bool:
    """Return True if today falls inside the renewal notice window.

    A contract that ends exactly notice_days from today needs notice today.
    """
    return days_until(end_date, today) <= notice_days
