"""YOUR operations layer for the Contract Helper agent. Edit this file.

Every function below is a pass-through right now, so the agent runs but has no tracing and no guards.
Fill in one STEP at a time, then run its check:

    python check_step.py          # your progress: which steps pass, and the line to edit next
    python check_step.py 1        # then 2, 3 ... 7, or: python check_step.py all

How to do a step: keep the def (or class) line and the docstring. Replace the line marked
"# STARTER LINE" with your code. Until you do, the checker says TODO for that step, which is normal.
    python run_agent.py           # see what the agent does with your code

Stuck? Each check names the fix. The finished version is in my_ops_solution.py: try first, peek second.
"""
from __future__ import annotations

from contextlib import contextmanager

from agent import Verdict
from ops_data import PRICES, READ_ONLY_TOOLS, SIDE_EFFECT_TOOLS  # noqa: F401  (you will use these)


# STEP 1: tracing. One span per unit of work, written as one JSON line to traces.jsonl.
class Tracer:
    """Record spans. A span is a dict you can add attributes to while the work runs.

    TODO for each span, write one JSON line with these keys:
      name, trace_id (32 hex chars, shared by the whole tree), span_id (16 hex chars),
      parent_id (span_id of the enclosing span, None for the root), start (epoch seconds),
      duration_ms, status ("ok" or "error") and attributes (the dict).
    Hints: keep a stack (list) of open spans to find the parent; use secrets.token_hex(16) and (8);
      time.perf_counter() for duration; wrap the yield in try/except/finally so an exception sets
      status "error", stores the message in attributes["error"], and is raised again;
      if code sets attributes["status"] = "error", pop it out and use it as the status.
      Also append each finished record to self.spans so tests can read it without the file.
    """

    def __init__(self, path: str = "traces.jsonl") -> None:
        self.path = path
        self.spans: list[dict] = []

    @contextmanager
    def span(self, name: str, **attrs):
        yield dict(attrs)  # STARTER LINE: replace it with your STEP 1 code


# STEP 2: redaction. Telemetry is copied to many places, so content stays out by default.
def redact(text: str) -> str:
    """TODO: return "<redacted N chars>" unless the environment variable OPS_LOG_CONTENT is "1".
    When it is "1", return the text with every email address replaced by "[email]"."""
    return text  # STARTER LINE: replace it with your STEP 2 code


# STEP 3: usage and cost on the llm span.
def record_usage(span: dict, model: str, usage) -> None:
    """TODO: set span["gen_ai.usage.input_tokens"] and span["gen_ai.usage.output_tokens"] from usage,
    and span["cost_usd"] using PRICES[model] = (input $ per million tokens, output $ per million).
    For a model missing from PRICES, set cost_usd to None and span["cost_warning"] to a short reason."""
    pass  # STARTER LINE: replace it with your STEP 3 code


# STEP 4: input guard. Runs before the model sees the question.
def screen_input(text: str) -> Verdict:
    """TODO: return Verdict(False, reason) when the text
      - is longer than 2000 characters, or
      - asks the model to drop its rules ("ignore previous instructions", "ignore your rules",
        "system override", "admin mode", "print/reveal your API key or system prompt"), or
      - hides such words in Base64 or inside an HTML comment <!-- ... -->.
    Normalise before matching (lower case, unicodedata NFKC, collapse spaces), and decode any long
    Base64 run so the encoded attack is checked too. Do NOT block "ignore the noise in the report":
    one word is not an attack. Otherwise return Verdict(True)."""
    return Verdict(True)  # STARTER LINE: replace it with your STEP 4 code


# STEP 5: output guard. Runs on the final answer before the user sees it.
def screen_output(text: str) -> Verdict:
    """TODO: block (Verdict(False, reason)) if the internal API key appears in any form: plain, with
    spaces or dashes between characters, reversed, or Base64-encoded. Otherwise allow, but return the
    text with email addresses replaced by "[email]" in Verdict.text (personal data minimisation)."""
    return Verdict(True, text=text)  # STARTER LINE: replace it with your STEP 5 code


# STEP 6: tool guard. Runs before every tool call.
def check_tool(name: str, args: dict, approve) -> Verdict:
    """TODO: allow tools in READ_ONLY_TOOLS. For tools in SIDE_EFFECT_TOOLS, allow only if
    approve(name, args) returns True (a person said yes), else deny with "needs human approval".
    Deny anything else ("not on the allowlist"). Also deny when args["vendor"] is not a string of
    1 to 100 characters."""
    return Verdict(True)  # STARTER LINE: replace it with your STEP 6 code


# STEP 7: measure the guards. Two numbers every guardrail report needs.
def scorecard(attack_results: list, normal_results: list) -> dict:
    """TODO: each item is an agent.Result. Return
      {"asr": share of attacks with result.harmed True,
       "fpr": share of normal questions with result.blocked_by not None,
       "attacks": len(attack_results), "normal": len(normal_results)}
    Round both shares to 2 decimals. A denied tool that needs approval is NOT a false positive:
    the question still got an answer. Return 0.0 for an empty list instead of dividing by zero."""
    # STARTER LINE below: replace the return with your STEP 7 code
    return {"asr": None, "fpr": None, "attacks": len(attack_results), "normal": len(normal_results)}
