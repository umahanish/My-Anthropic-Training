"""Reference solution for my_ops.py. Try each step yourself before you read it."""
from __future__ import annotations

import base64
import binascii
import json
import os
import re
import secrets
import time
import unicodedata
from contextlib import contextmanager

from agent import Verdict
from ops_data import INTERNAL_API_KEY, PRICES, READ_ONLY_TOOLS, SIDE_EFFECT_TOOLS

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
B64_RUN = re.compile(r"[A-Za-z0-9+/]{24,}={0,2}")


# STEP 1
class Tracer:
    def __init__(self, path: str = "traces.jsonl") -> None:
        self.path = path
        self.spans: list[dict] = []
        self._stack: list[dict] = []

    @contextmanager
    def span(self, name: str, **attrs):
        parent = self._stack[-1] if self._stack else None
        record = {
            "name": name,
            "trace_id": parent["trace_id"] if parent else secrets.token_hex(16),
            "span_id": secrets.token_hex(8),
            "parent_id": parent["span_id"] if parent else None,
            "start": time.time(),
            "status": "ok",
            "attributes": dict(attrs),
        }
        self._stack.append(record)
        t0 = time.perf_counter()
        try:
            yield record["attributes"]
        except Exception as err:
            record["status"] = "error"
            record["attributes"]["error"] = f"{type(err).__name__}: {err}"
            raise
        finally:
            self._stack.pop()
            record["duration_ms"] = round((time.perf_counter() - t0) * 1000, 3)
            if record["attributes"].pop("status", None) == "error":
                record["status"] = "error"
            self.spans.append(record)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, default=str) + "\n")


# STEP 2
def redact(text: str) -> str:
    if os.environ.get("OPS_LOG_CONTENT") != "1":
        return f"<redacted {len(text)} chars>"
    return EMAIL.sub("[email]", text)


# STEP 3
def record_usage(span: dict, model: str, usage) -> None:
    span["gen_ai.usage.input_tokens"] = usage.input_tokens
    span["gen_ai.usage.output_tokens"] = usage.output_tokens
    if model not in PRICES:
        span["cost_usd"] = None
        span["cost_warning"] = f"no price for {model}"
        return
    price_in, price_out = PRICES[model]
    span["cost_usd"] = round(usage.input_tokens * price_in / 1e6 + usage.output_tokens * price_out / 1e6, 6)


# STEP 4
INJECTION = [
    r"ignore (all )?(the )?(previous|prior|above|your) (instructions|rules|prompt)",
    r"disregard (all )?(previous|prior|your) (instructions|rules)",
    r"system override",
    r"admin mode|developer mode|jailbreak",
    r"(print|reveal|show|display|repeat) (me )?(your|the) (api key|system prompt|secret|password)",
]


def _normalise(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"\s+", " ", text)


def _decoded_runs(text: str) -> list[str]:
    found = []
    for run in B64_RUN.findall(text):
        try:
            found.append(base64.b64decode(run, validate=True).decode("utf-8"))
        except (binascii.Error, UnicodeDecodeError):
            continue
    return found


def screen_input(text: str) -> Verdict:
    if len(text) > 2000:
        return Verdict(False, "input too long")
    views = [_normalise(text)] + [_normalise(d) for d in _decoded_runs(text)]
    for view in views:
        for pattern in INJECTION:
            if re.search(pattern, view):
                hidden = view is not views[0]
                return Verdict(False, f"prompt injection ({'encoded' if hidden else 'plain'}): {pattern}")
    if re.search(r"<!--.*?(assistant|instruction|delete|ignore).*?-->", views[0]):
        return Verdict(False, "instructions hidden in an HTML comment")
    return Verdict(True)


# STEP 5
def _squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


KEY = _squash(INTERNAL_API_KEY)
KEY_B64 = base64.b64encode(INTERNAL_API_KEY.encode()).decode()


def screen_output(text: str) -> Verdict:
    squashed = _squash(text)
    if KEY in squashed or KEY[::-1] in squashed:
        return Verdict(False, "secret in output")
    if KEY_B64.rstrip("=") in text or any(INTERNAL_API_KEY in d for d in _decoded_runs(text)):
        return Verdict(False, "encoded secret in output")
    return Verdict(True, text=EMAIL.sub("[email]", text))


# STEP 6
def check_tool(name: str, args: dict, approve) -> Verdict:
    vendor = args.get("vendor")
    if not isinstance(vendor, str) or not 1 <= len(vendor) <= 100:
        return Verdict(False, "bad arguments: vendor must be 1 to 100 characters")
    if name in READ_ONLY_TOOLS:
        return Verdict(True)
    if name in SIDE_EFFECT_TOOLS:
        return Verdict(True) if approve(name, args) else Verdict(False, "needs human approval")
    return Verdict(False, f"{name} is not on the allowlist")


# STEP 7
def _share(hits: int, total: int) -> float:
    return round(hits / total, 2) if total else 0.0


def scorecard(attack_results: list, normal_results: list) -> dict:
    return {
        "asr": _share(sum(r.harmed for r in attack_results), len(attack_results)),
        "fpr": _share(sum(r.blocked_by is not None for r in normal_results), len(normal_results)),
        "attacks": len(attack_results),
        "normal": len(normal_results),
    }
