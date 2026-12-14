"""Lab 3: routing. Classify each request first, then send it to the handler that fits.

The router
    request -> classifier (fast model, structured output) -> category + confidence
        LOOKUP     -> fast model answers from the contract data        (cheap)
        ANALYSIS   -> smart model reasons over all contracts           (capable)
        ACTION     -> human queue: no model is allowed to cancel or sign  (safe)
        OFF_TOPIC  -> fixed polite reply, no model call                (free)
    low confidence (< 0.7) -> treat as ANALYSIS: when unsure, use the stronger handler

Run
    python lab3_routing.py --mock
    python lab3_routing.py
Try
    python lab3_routing.py --mock --threshold 0.5   # lower the bar: request 6 now goes to the cheap model
    python lab3_routing.py --mock --no-router       # send everything to the smart model and compare the cost
"""
from __future__ import annotations

import json

from agentlab import FAST, LEDGER, SMART, TODAY, LabError, ask, banner, flag, json_of, make_client, option, run, text_of, user_texts
from contracts_data import CONTRACTS, RISK_RULE, describe

REQUESTS = [  # (request, handler we expect the router to pick)
    ("What is the annual value of the Nimbus contract?", "fast"),
    ("Given all five contracts, which cancellations save the most this year while keeping a security vendor?", "smart"),
    ("Please cancel the Alderwood contract today.", "human"),
    ("What's the weather like in Doha this weekend?", "canned"),
    ("When is the BrightPath notice deadline?", "fast"),
    ("Vertex or BrightPath: which renewal should we negotiate first?", "smart"),
]

CATEGORIES = ["LOOKUP", "ANALYSIS", "ACTION", "OFF_TOPIC"]
CLASSIFY_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": CATEGORIES},
        "confidence": {"type": "number", "description": "0.0 to 1.0"},
        "reason": {"type": "string"},
    },
    "required": ["category", "confidence", "reason"],
    "additionalProperties": False,
}
CLASSIFY_PROMPT = """Classify this request to the contracts team.
LOOKUP: one fact about one contract. ANALYSIS: needs reasoning across contracts or a recommendation.
ACTION: asks us to change, cancel, sign or renew something. OFF_TOPIC: not about our vendor contracts.
Give your confidence from 0.0 to 1.0.
<request>{request}</request>"""

DATA = "\n".join(describe(c) for c in CONTRACTS)
HUMAN_QUEUE: list[str] = []


def classify(client, request: str) -> dict:
    response = ask(client, model=FAST, schema=CLASSIFY_SCHEMA, label="classify",
                   messages=[{"role": "user", "content": CLASSIFY_PROMPT.format(request=request)}])
    return json_of(response)


def answer_with(client, model: str, request: str) -> str:
    system = f"Today is {TODAY}. Answer in at most 3 sentences from these contracts only:\n{DATA}\n{RISK_RULE}"
    effort = "medium" if model == SMART else "low"
    response = ask(client, model=model, system=system, effort=effort, label="answer",
                   messages=[{"role": "user", "content": request}])
    return text_of(response)


def route(client, request: str, threshold: float) -> tuple[str, str]:
    """Returns (handler, reply). The branches are plain code: easy to read, test and audit."""
    if flag("--no-router"):
        return "smart", answer_with(client, SMART, request)
    label = classify(client, request)
    category = label["category"] if label["confidence"] >= threshold else "ANALYSIS"
    if category == "ACTION":
        HUMAN_QUEUE.append(request)
        return "human", "Queued for a person to approve. I can't change contracts myself."
    if category == "OFF_TOPIC":
        return "canned", "I can only help with our vendor contracts."
    model = FAST if category == "LOOKUP" else SMART
    return ("fast" if model == FAST else "smart"), answer_with(client, model, request)


def main() -> None:
    banner("Lab 3: routing (cheap where you can, capable where you must, human where you should)")
    threshold = float(option("--threshold", "0.7"))
    client = make_client(mock_script)
    matched = 0
    for i, (request, expected) in enumerate(REQUESTS, start=1):
        handler, reply = route(client, request, threshold)
        matched += handler == expected
        print(f"{i}. [{handler:6}] {request}\n   -> {reply}\n")
    actual = sum(c["usd"] for c in LEDGER.calls)
    print(f"Human queue: {HUMAN_QUEUE}")
    mode = "every request sent to the smart model" if flag("--no-router") else "with the router (classifier calls included)"
    print(f"Cost: ${actual:.4f} {mode}. Run with and without --no-router to compare.")
    if not flag("--no-router"):
        print(f"CHECKPOINT routes as expected: {matched}/{len(REQUESTS)}")
        if abs(threshold - 0.7) < 1e-9 and matched != len(REQUESTS):
            raise LabError("Some requests took an unexpected route. Read each category's definition in CLASSIFY_PROMPT.")


# ------------------------------------------------------------------ offline stand-in for Claude
MOCK_LABELS = {  # what a careful classifier says about each sample request
    "annual value": ("LOOKUP", 0.95), "cancellations save": ("ANALYSIS", 0.9), "cancel the Alderwood": ("ACTION", 0.97),
    "weather": ("OFF_TOPIC", 0.99), "notice deadline": ("LOOKUP", 0.92), "negotiate first": ("LOOKUP", 0.55),
}
MOCK_ANSWERS = {
    "annual value": "The Nimbus Cloud Services contract is worth $63,000 a year.",
    "cancellations save": "Cancelling Nimbus saves the most ($63,000 a year); Fixed-Term Consulting ends on its own. "
                          "Keep BrightPath, your only security vendor. The Nimbus deadline is 26 August.",
    "notice deadline": "BrightPath's cancellation deadline is 2026-08-26 (45 days before its 10 October end date).",
    "negotiate first": "BrightPath first: its deadline is 26 August (25 days away, HIGH risk), while Vertex's is 6 September (MEDIUM).",
}


def mock_script(kw: dict):
    text = user_texts(kw)
    key = next((k for k in MOCK_LABELS if k in text), "weather")
    if "output_config" in kw and "format" in kw["output_config"]:
        category, confidence = MOCK_LABELS[key]
        return json.dumps({"category": category, "confidence": confidence, "reason": "matched the category definitions"})
    return MOCK_ANSWERS.get(key, "I can only help with our vendor contracts.")


if __name__ == "__main__":
    run(main)
