"""Excess baggage fees for checked bags.

Sample code for training only, not a real airline's fare rules.
It contains ONE deliberate bug for Lesson 7.9b. Don't fix it by hand:
the lab asks Claude Code to find it, fix it and open a pull request.
"""

FREE_ALLOWANCE_KG = 23   # each passenger may check one bag up to this weight for free
RATE_PER_KG = 15.0       # fee for each kilogram over the allowance
MIN_CHARGE = 50.0        # any overweight bag costs at least this much


def excess_fee(weight_kg: float) -> float:
    """Return the fee for one checked bag.

    A bag at or under the free allowance costs nothing. Over it, the fee is
    RATE_PER_KG for each extra kilogram, and never less than MIN_CHARGE.
    """
    if weight_kg <= 0:
        raise ValueError("weight_kg must be more than 0")
    if weight_kg >= FREE_ALLOWANCE_KG:
        extra = weight_kg - FREE_ALLOWANCE_KG
        return max(MIN_CHARGE, round(extra * RATE_PER_KG, 2))
    return 0.0
