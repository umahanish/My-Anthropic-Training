from datetime import date

from contracts import load_contracts


def test_register_loads_every_row():
    """The sample register has six vendors."""
    assert len(load_contracts()) == 6


def test_dates_are_parsed():
    """end_date is a real date, not a string."""
    nimbus = next(c for c in load_contracts() if c.vendor == "Nimbus Cloud Services")
    assert nimbus.end_date == date(2026, 8, 31)
