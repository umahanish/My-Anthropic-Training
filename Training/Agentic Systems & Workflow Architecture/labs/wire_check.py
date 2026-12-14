"""Offline check of the *real* SDK path, for trainers (used by run_all_checks.py --wire).

--mock replaces the Anthropic client entirely. This module instead keeps the real
anthropic.Anthropic client and swaps only its HTTP transport, so each request is built
and serialised by the SDK exactly as in a live run, then checked against the rules the
5.5 models enforce. The reply comes from the lab's own mock script, parsed by the SDK
into its real response types. No network, no key, no cost.

A request that breaks a rule gets an HTTP 400 back, so the lab fails the same way it
would against the real API.
"""
from __future__ import annotations

import json

from agentlab import FALLBACK_BETA, FALLBACK_MODELS, PRICES, Script, _response_dict

BANNED_SAMPLING = ("temperature", "top_p", "top_k")


def _schema_problems(schema: dict, path: str = "schema") -> list[str]:
    """Structured outputs need additionalProperties: false and a required list on every object."""
    problems = []
    if schema.get("type") == "object":
        if schema.get("additionalProperties") is not False:
            problems.append(f"{path}: objects need additionalProperties: false")
        if "required" not in schema:
            problems.append(f"{path}: objects need a required list")
        for name, sub in schema.get("properties", {}).items():
            problems += _schema_problems(sub, f"{path}.{name}")
    if schema.get("type") == "array" and isinstance(schema.get("items"), dict):
        problems += _schema_problems(schema["items"], f"{path}[]")
    return problems


def _tool_problems(tools: list) -> list[str]:
    problems = []
    for tool in tools:
        if tool.get("strict"):
            problems += _schema_problems(tool.get("input_schema", {}), f"tool {tool.get('name')}")
    return problems


def request_problems(body: dict, beta_header: str) -> list[str]:
    """Every rule the request breaks; an empty list means it would be accepted."""
    model = body.get("model", "")
    problems = [f"{k} is not accepted by the 5.5 models" for k in BANNED_SAMPLING if k in body]
    if model not in PRICES:
        problems.append(f"unexpected model {model!r}")
    if body.get("thinking", {}).get("type") not in (None, "adaptive"):
        problems.append("thinking must be omitted or adaptive on the 5.5 models")
    if body.get("tool_choice", {}).get("type") in ("any", "tool"):
        problems.append("forced tool_choice (any/tool) is rejected on the 5.5 models")
    if body.get("messages") and body["messages"][-1]["role"] == "assistant":
        problems.append("assistant prefill is rejected on the 5.5 models")
    if body.get("max_tokens", 0) < 1024:
        problems.append("max_tokens under 1024 risks an empty reply once thinking runs")
    wants_fallback = model in FALLBACK_MODELS
    if wants_fallback and (body.get("fallbacks") != "default" or FALLBACK_BETA not in beta_header):
        problems.append("Sonnet/Opus 5.5 calls should send fallbacks='default' with the fallback beta")
    if not wants_fallback and "fallbacks" in body:
        problems.append(f"{model} has no server-side fallback")
    fmt = body.get("output_config", {}).get("format")
    if fmt:
        problems += _schema_problems(fmt.get("schema", {}))
    return problems + _tool_problems(body.get("tools", []))


def wire_client(script: Script):
    import httpx2
    from anthropic import Anthropic, DefaultHttpxClient

    def handle(request: "httpx2.Request") -> "httpx2.Response":
        body = json.loads(request.content)
        problems = request_problems(body, request.headers.get("anthropic-beta", ""))
        if problems:
            error = {"type": "error", "error": {"type": "invalid_request_error", "message": "; ".join(problems)}}
            return httpx2.Response(400, json=error)
        return httpx2.Response(200, json=_response_dict(body, script(body)))

    print("[wire test: real SDK, requests checked offline, no API calls]\n")
    return Anthropic(api_key="wire-test", max_retries=0,
                     http_client=DefaultHttpxClient(transport=httpx2.MockTransport(handle)))
