"""Lab 1: choose the model (and effort) for each task with data, not opinion.

You are the platform team. Seven teams want to call Claude from their own systems through the API.
labs/data/benchmark_results.json holds, for each task ("route"), how often each model and effort
level got the answer right on a test set, plus the monthly volume and token counts.

Your job: write the routing policy "the cheapest configuration that meets the accuracy bar".

Work through the steps in order. After each one, check it:

    python check.py lab1 --step 1      (then 2, 3, 4)
    python check.py lab1               (your progress, and the line to edit next)
    python lab1_model_choice.py        (prints your routing table once step 4 passes)

A configuration is written "model@effort", for example "claude-haiku-5-5@medium".

How to do a step: keep the def line, write your code where it says YOUR CODE FOR STEP N GOES HERE,
then delete the raise NotImplementedError(...) line under it. [TODO] from the checker just means
"not written yet".
"""
from __future__ import annotations

import labkit

DATA = labkit.load_json("benchmark_results.json")
ROUTES = DATA["routes"]
EFFORT_MULTIPLIER = DATA["effort_output_multiplier"]


# STEP 1: price one API call.
# labkit.PRICES[model] is (input $, output $) per MILLION tokens.
# Twist: for claude-haiku-5-5 only, a prompt over labkit.HAIKU_LONG_PROMPT_TOKENS input tokens is billed
# at labkit.HAIKU_LONG_PROMPT_PRICES instead. (Other models have no long-prompt surcharge.)
def cost_per_call(model: str, input_tokens: int, output_tokens: int) -> float:  # keep this line
    """Return the USD cost of one call."""
    # YOUR CODE FOR STEP 1 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 1: look up the prices, apply the Haiku long-prompt rule, return the cost")  # <- DELETE this line


# STEP 2: price a route for a month.
# Split the config into model and effort: model, effort = config.split("@")
# Output tokens per call = route["output_tokens"] * EFFORT_MULTIPLIER[effort]
# Monthly cost = cost_per_call(...) * route["calls_per_month"]
def monthly_cost(route: dict, config: str) -> float:  # keep this line
    """Return the USD cost per month of running this route on this configuration."""
    # YOUR CODE FOR STEP 2 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 2: use cost_per_call and the effort multiplier")  # <- DELETE this line


# STEP 3: the routing policy.
# Keep only configurations whose accuracy is >= route["accuracy_bar"].
# Return the cheapest one by monthly_cost. If two cost the same, prefer the more accurate one.
# If NONE meets the bar, return None: that task needs a human in the loop or a redesign.
def pick_config(route: dict) -> str | None:  # keep this line
    """Return the cheapest configuration that meets the bar, or None."""
    # YOUR CODE FOR STEP 3 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 3: filter by accuracy_bar, then take the cheapest")  # <- DELETE this line


# STEP 4: the savings story for your CFO.
# Compare your policy with the lazy default "send everything to claude-opus-5-5@high".
# Return (policy_total, baseline_total) in USD per month, over routes where pick_config is not None.
# A route that lacks an "claude-opus-5-5@high" entry still has a baseline cost: price it anyway.
def savings_vs_baseline(baseline: str = "claude-opus-5-5@high") -> tuple[float, float]:  # keep this line
    """Return (monthly cost with your policy, monthly cost if every route used the baseline)."""
    # YOUR CODE FOR STEP 4 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 4: sum monthly_cost for both, over the routes your policy can serve")  # <- DELETE this line


if __name__ == "__main__":
    import sys

    # Shows your result once every step is written. Until then it says which step is still to do.
    labkit.run_lab_file(sys.modules[__name__], "lab1", labkit.report_lab1)
