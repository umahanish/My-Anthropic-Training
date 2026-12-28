import pytest

from baggage_fees import excess_fee


def test_light_bag_is_free():
    assert excess_fee(18) == 0.0


def test_bag_at_the_allowance_is_free():
    assert excess_fee(23) == 0.0


def test_heavy_bag_pays_per_kilogram():
    assert excess_fee(30) == 105.0


def test_small_excess_pays_the_minimum():
    assert excess_fee(24) == 50.0


def test_weight_must_be_positive():
    with pytest.raises(ValueError):
        excess_fee(0)
