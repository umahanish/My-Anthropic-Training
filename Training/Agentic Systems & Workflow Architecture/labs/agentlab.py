"""Shared helpers for the Module 8 labs (Agentic Systems & Workflow Architecture).

Every lab runs in one of two modes:

    python lab1_agent_loop.py --mock    # offline: a scripted stand-in for Claude, no key, no cost
    python lab1_agent_loop.py           # live: real Claude API calls

Live mode finds credentials the same way the Anthropic SDK does: `ant auth login`
(recommended on your own machine) or the ANTHROPIC_API_KEY environment variable.
A `.env` file in this folder, the course folder or the repository root is also read.

What this module gives the labs:
    make_client(script)  real client, or the offline stand-in when --mock is set
    ask(...)             one Messages API call, written the way the 5.5 models need it
    text_of / json_of    read a response safely
    LEDGER               every call's model, tokens, seconds and estimated cost
    run(main)            start a lab with friendly errors instead of stack traces

Rules for the Claude 5.5 models that every lab follows (each breaks with HTTP 400):
    - no temperature / top_p / top_k
    - no thinking={"type": "disabled"} and no thinking budgets: depth is set with
      output_config={"effort": "low" | "medium" | "high"}
    - no forced tool use (tool_choice "any" or "tool"): use "auto" plus strict tools
    - no assistant prefill: use structured outputs (output_config.format) for JSON
"""
from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass, field
from itertools import count
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Union

# ------------------------------------------------------------------ models and prices
FAST = os.getenv("LAB_FAST_MODEL", "claude-haiku-5-5")      # cheap, quick: classify, extract, workers
SMART = os.getenv("LAB_SMART_MODEL", "claude-sonnet-5-5")   # stronger: plan, reason, write
OPUS = "claude-opus-5-5"

# USD per million tokens (input, output), first-party API list prices checked Dec 2026.
# Haiku 5.5's price applies to prompts up to 100K tokens. Check the pricing page before quoting.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}

# Server-side refusal fallback: if a safety classifier declines a request on Sonnet/Opus 5.5,
# the API retries it on a suitable model instead of returning a refusal. Haiku has no fallback.
FALLBACK_BETA = "server-side-fallback-2026-07-01"
FALLBACK_MODELS = {"claude-sonnet-5-5", "claude-opus-5-5"}

TODAY = "2026-08-01"  # the course scenario's fixed "today", so every answer is checkable

HERE = Path(__file__).resolve().parent


class LabError(RuntimeError):
    """A problem the student can fix; printed without a stack trace."""


def is_mock() -> bool:
    return "--mock" in sys.argv or os.getenv("LAB_MOCK") == "1"


def flag(name: str) -> bool:
    return name in sys.argv


def option(name: str, default: str) -> str:
    """Value after a command-line option, e.g. option('--max-steps', '6')."""
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


# ------------------------------------------------------------------ cost and latency ledger
@dataclass
class Ledger:
    calls: list[dict] = field(default_factory=list)

    def add(self, label: str, model: str, usage: Any, seconds: float) -> None:
        tin = int(getattr(usage, "input_tokens", 0) or 0)
        tout = int(getattr(usage, "output_tokens", 0) or 0)
        price_in, price_out = PRICES.get(model, (0.0, 0.0))
        usd = (tin * price_in + tout * price_out) / 1_000_000
        self.calls.append({"label": label, "model": model, "in": tin, "out": tout,
                           "seconds": round(seconds, 2), "usd": usd})

    def summary(self) -> str:
        if not self.calls:
            return "No model calls were made."
        tin = sum(c["in"] for c in self.calls)
        tout = sum(c["out"] for c in self.calls)
        usd = sum(c["usd"] for c in self.calls)
        models = sorted({c["model"] for c in self.calls})
        note = " (mock: token counts are estimates)" if is_mock() else ""
        return (f"{len(self.calls)} model calls | tokens in {tin}, out {tout} | "
                f"est. ${usd:.4f} | models: {', '.join(models)}{note}")


LEDGER = Ledger()


# ------------------------------------------------------------------ reading responses
def text_of(response) -> str:
    """Join the text blocks of a response. Thinking and tool blocks are skipped."""
    parts = [b.text for b in response.content if b.type == "text"]
    if not parts:
        kinds = [b.type for b in response.content]
        raise LabError(f"Claude returned no text (stop_reason={response.stop_reason!r}, blocks={kinds}). "
                       "If stop_reason is 'max_tokens', raise max_tokens.")
    return "".join(parts).strip()


def json_of(response) -> dict:
    """Parse a structured-output response. The schema guarantees valid JSON."""
    return json.loads(text_of(response))


def check_stop(response) -> None:
    """Fail clearly on stop reasons a lab cannot continue from."""
    if response.stop_reason == "refusal":
        details = getattr(response, "stop_details", None)
        category = getattr(details, "category", None) if details else None
        raise LabError(f"Claude declined this request (refusal, category={category!r}). Rephrase the input.")
    if response.stop_reason == "max_tokens":
        print("  [warning] the reply was cut off at max_tokens; raise max_tokens for a full answer")


# ------------------------------------------------------------------ one model call
def ask(client, *, model: str, messages: list, max_tokens: int = 4000, system: str | None = None,
        tools: list | None = None, schema: dict | None = None, effort: str = "low", label: str = ""):
    """One Messages API call with the settings these labs use.

    schema   -> structured output: the reply's text is JSON that matches the schema
    effort   -> how hard the model thinks (low is plenty for short lab tasks)
    Sonnet/Opus 5.5 calls go through the beta endpoint with server-side refusal fallback.
    """
    output_config: dict = {"effort": effort}
    if schema:
        output_config["format"] = {"type": "json_schema", "schema": schema}
    kw: dict = {"model": model, "max_tokens": max_tokens, "messages": messages, "output_config": output_config}
    if system:
        kw["system"] = system
    if tools:
        kw["tools"] = tools
    started = time.perf_counter()
    if model in FALLBACK_MODELS:
        response = client.beta.messages.create(betas=[FALLBACK_BETA], fallbacks="default", **kw)
    else:
        response = client.messages.create(**kw)
    LEDGER.add(label or model, model, response.usage, time.perf_counter() - started)
    check_stop(response)
    return response


# ------------------------------------------------------------------ offline stand-in for Claude
# A "script" is a function the lab writes: it receives the request (a dict like the one the
# SDK sends) and returns either a string (one text block) or a list of content-block dicts,
# for example [tool_call("get_contract", {"vendor": "Nimbus"})].
Reply = Union[str, list]
Script = Callable[[dict], Reply]
_ids = count(1)


def tool_call(name: str, tool_input: dict) -> dict:
    """A tool_use block for a mock script."""
    return {"type": "tool_use", "id": f"toolu_mock_{next(_ids):03d}", "name": name, "input": tool_input}


def _blocks(reply: Reply) -> list[dict]:
    return [{"type": "text", "text": reply}] if isinstance(reply, str) else reply


def _estimate_tokens(kw: dict, blocks: list[dict]) -> tuple[int, int]:
    sent = json.dumps(kw.get("messages", ""), default=str) + str(kw.get("system", "")) + json.dumps(kw.get("tools", ""))
    got = json.dumps(blocks)
    return max(1, len(sent) // 4), max(1, len(got) // 4)


def _response_dict(kw: dict, reply: Reply) -> dict:
    blocks = _blocks(reply)
    tin, tout = _estimate_tokens(kw, blocks)
    stop = "tool_use" if any(b["type"] == "tool_use" for b in blocks) else "end_turn"
    return {"id": f"msg_mock_{next(_ids):03d}", "type": "message", "role": "assistant", "model": kw.get("model"),
            "content": blocks, "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": tin, "output_tokens": tout}}


def _as_namespace(value):
    """Dicts become attribute objects, like SDK models. Tool inputs stay plain dicts, as in the SDK."""
    if isinstance(value, dict):
        return SimpleNamespace(**{k: v if k == "input" else _as_namespace(v) for k, v in value.items()})
    if isinstance(value, list):
        return [_as_namespace(v) for v in value]
    return value


class _FakeMessages:
    def __init__(self, script: Script, latency: float):
        self._script, self._latency = script, latency

    def create(self, **kw):
        kw.pop("betas", None)
        kw.pop("fallbacks", None)
        time.sleep(self._latency)
        return _as_namespace(_response_dict(kw, self._script(kw)))


class FakeClaude:
    """Looks like anthropic.Anthropic() for the calls the labs make. No network."""

    def __init__(self, script: Script, latency: float = 0.3):
        self.messages = _FakeMessages(script, latency)
        self.beta = SimpleNamespace(messages=self.messages)


def make_client(script: Script, latency: float = 0.3):
    """The offline stand-in when --mock is set; otherwise the real Anthropic client."""
    if is_mock():
        print("[mock mode: Claude is simulated, no API calls, no cost]\n")
        return FakeClaude(script, latency)
    if os.getenv("LAB_WIRE_TEST") == "1":  # used by run_all_checks.py --wire
        from wire_check import wire_client
        return wire_client(script)
    _load_dotenv()
    try:
        from anthropic import Anthropic
    except ImportError as exc:
        raise LabError("The anthropic package is missing. Run: pip install -r requirements.txt") from exc
    return Anthropic()


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    for folder in (HERE, HERE.parent, HERE.parents[2]):
        env = folder / ".env"
        if env.is_file():
            load_dotenv(env)
            return


# ------------------------------------------------------------------ helpers for mock scripts
def user_texts(kw: dict) -> str:
    """All text the user side has sent so far (prompts and tool results), joined."""
    out = []
    for m in kw["messages"]:
        if m["role"] != "user":
            continue
        content = m["content"]
        if isinstance(content, str):
            out.append(content)
            continue
        for c in content:
            if isinstance(c, dict):
                out.append(str(c.get("text", c.get("content", ""))))
    return "\n".join(out)


def tool_results(kw: dict) -> list[dict]:
    """Every tool_result block sent so far, oldest first."""
    found = []
    for m in kw["messages"]:
        if m["role"] == "user" and isinstance(m["content"], list):
            found += [c for c in m["content"] if isinstance(c, dict) and c.get("type") == "tool_result"]
    return found


# ------------------------------------------------------------------ running a lab
def banner(title: str) -> None:
    print("=" * 72)
    print(title)
    print("=" * 72)


def run(main: Callable[[], None]) -> None:
    """Run a lab; turn common setup problems into one readable line."""
    try:
        main()
    except LabError as exc:
        sys.exit(f"\nLAB ERROR: {exc}")
    except Exception as exc:  # map SDK errors without importing anthropic in mock mode
        name = type(exc).__name__
        hints = {
            "AuthenticationError": "No valid credentials. Run `ant auth login` or set ANTHROPIC_API_KEY, or add --mock.",
            "PermissionDeniedError": "Your key cannot use this model or feature. Try --mock, or ask your admin.",
            "APIConnectionError": "Cannot reach api.anthropic.com. Check the network or proxy, or add --mock.",
            "RateLimitError": "Rate limited. Wait a minute and run again.",
            "NotFoundError": "Model not found. Check LAB_FAST_MODEL / LAB_SMART_MODEL.",
            "BadRequestError": "The API rejected the request: read the message above the hint.",
        }
        if name in hints:
            sys.exit(f"\nLAB ERROR ({name}): {exc}\nHint: {hints[name]}")
        raise
    print("\n" + LEDGER.summary())
