import pytest

from baggage_fees import excess_fee


def test_standard_is_the_default():
    assert excess_fee(30) == excess_fee(30, tier="standard")


def test_silver_gets_five_more_kilograms():
    assert excess_fee(28, tier="silver") == 0.0
    assert excess_fee(30, tier="silver") == 50.0


def test_gold_gets_ten_more_kilograms():
    assert excess_fee(33, tier="gold") == 0.0
    assert excess_fee(40, tier="gold") == 105.0


def test_unknown_tier_is_refused():
    with pytest.raises(ValueError):
        excess_fee(20, tier="platinum")
