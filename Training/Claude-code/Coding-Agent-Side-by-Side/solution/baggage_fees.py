"""Excess baggage fees for checked bags.

Sample code for training only, not a real airline's fare rules.
Reference answer for Lesson 7.9b: the boundary bug is fixed (Step 5) and
frequent-flyer tiers are added (Step 6).
"""

FREE_ALLOWANCE_KG = 23   # each passenger may check one bag up to this weight for free
RATE_PER_KG = 15.0       # fee for each kilogram over the allowance
MIN_CHARGE = 50.0        # any overweight bag costs at least this much
TIER_EXTRA_KG = {"standard": 0, "silver": 5, "gold": 10}  # extra free kilograms by tier


def excess_fee(weight_kg: float, tier: str = "standard") -> float:
    """Return the fee for one checked bag.

    A bag at or under the free allowance (plus the tier's extra kilograms) costs
    nothing. Over it, the fee is RATE_PER_KG for each extra kilogram, and never
    less than MIN_CHARGE. An unknown tier raises ValueError.
    """
    if weight_kg <= 0:
        raise ValueError("weight_kg must be more than 0")
    if tier not in TIER_EXTRA_KG:
        raise ValueError(f"unknown tier {tier!r}; use one of {', '.join(TIER_EXTRA_KG)}")
    allowance = FREE_ALLOWANCE_KG + TIER_EXTRA_KG[tier]
    if weight_kg > allowance:
        extra = weight_kg - allowance
        return max(MIN_CHARGE, round(extra * RATE_PER_KG, 2))
    return 0.0
