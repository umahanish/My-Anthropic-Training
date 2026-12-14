"""Lab 1 reference solution (trainers). Students: try the lab first."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so labkit imports when run directly

from labkit import HAIKU_LONG_PROMPT_PRICES, HAIKU_LONG_PROMPT_TOKENS, PRICES, load_json, report_lab1

DATA = load_json("benchmark_results.json")
ROUTES = DATA["routes"]
EFFORT_MULTIPLIER = DATA["effort_output_multiplier"]


def cost_per_call(model: str, input_tokens: int, output_tokens: int) -> float:
    price_in, price_out = PRICES[model]
    if model == "claude-haiku-5-5" and input_tokens > HAIKU_LONG_PROMPT_TOKENS:
        price_in, price_out = HAIKU_LONG_PROMPT_PRICES
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


def monthly_cost(route: dict, config: str) -> float:
    model, effort = config.split("@")
    out_tokens = route["output_tokens"] * EFFORT_MULTIPLIER[effort]
    return cost_per_call(model, route["input_tokens"], out_tokens) * route["calls_per_month"]


def pick_config(route: dict) -> str | None:
    good = [c for c, acc in route["accuracy"].items() if acc >= route["accuracy_bar"]]
    if not good:
        return None
    return min(good, key=lambda c: (monthly_cost(route, c), -route["accuracy"][c]))


def savings_vs_baseline(baseline: str = "claude-opus-5-5@high") -> tuple[float, float]:
    served = [(r, pick_config(r)) for r in ROUTES.values()]
    served = [(r, p) for r, p in served if p]
    return (sum(monthly_cost(r, p) for r, p in served),
            sum(monthly_cost(r, baseline) for r, _ in served))


if __name__ == "__main__":
    import sys

    report_lab1(sys.modules[__name__])
