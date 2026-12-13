from datetime import date

import pytest

from contracts import Contract, expiring_within

TODAY = date(2026, 8, 1)


def make(vendor: str, end: date) -> Contract:
    return Contract(vendor, "service", end, 30, 1000, "owner")


def test_includes_contract_inside_window():
    """A contract ending in 10 days is inside a 30-day window."""
    assert [c.vendor for c in expiring_within([make("A", date(2026, 8, 11))], 30, TODAY)] == ["A"]


def test_includes_contract_ending_today():
    """Zero days left still counts."""
    assert len(expiring_within([make("A", TODAY)], 30, TODAY)) == 1


def test_excludes_contract_already_ended():
    """A contract that ended yesterday is not upcoming."""
    assert expiring_within([make("A", date(2026, 7, 31))], 30, TODAY) == []


def test_sorted_by_date_then_vendor():
    """Nearest end date first; ties by vendor name."""
    items = [make("B", date(2026, 8, 5)), make("A", date(2026, 8, 5)), make("C", date(2026, 8, 2))]
    assert [c.vendor for c in expiring_within(items, 30, TODAY)] == ["C", "A", "B"]


def test_negative_days_rejected():
    """A negative window is a mistake by the caller."""
    with pytest.raises(ValueError):
        expiring_within([], -1, TODAY)


def test_empty_list():
    """No contracts in, no contracts out."""
    assert expiring_within([], 30, TODAY) == []
