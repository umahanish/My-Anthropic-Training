"""Lab 5 reference solution. Try the lab yourself first: python check.py lab5 --step 1"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import labkit  # noqa: E402

KINDS = ("allow", "ask", "deny")


def _scopes(layers: dict) -> list[dict]:
    return [layers.get(scope) or {} for scope in labkit.PRECEDENCE]


def layer_value(layers: dict, key: str):
    for scope in _scopes(layers):
        if key in scope:
            return scope[key]
    return None


def _merge(lists: list[list]) -> list:
    merged: list = []
    for items in lists:
        merged.extend(item for item in items if item not in merged)
    return merged


def merged_rules(layers: dict, kind: str) -> list[str]:
    managed = layers.get("managed") or {}
    scopes = [managed] if managed.get("allowManagedPermissionRulesOnly") else _scopes(layers)
    return _merge([scope.get("permissions", {}).get(kind, []) for scope in scopes])


def effective_settings(layers: dict) -> dict:
    keys = _merge([list(scope) for scope in _scopes(layers)])
    settings: dict = {}
    for key in keys:
        values = [scope[key] for scope in _scopes(layers) if key in scope]
        if key == "permissions":
            extra = _merge([list(v) for v in values])
            settings[key] = {k: layer_value({s: l.get("permissions", {}) for s, l in layers.items()}, k)
                             for k in extra if k not in KINDS}
            settings[key].update({kind: merged_rules(layers, kind) for kind in KINDS})
        elif key == "maxEffortLevel":
            settings[key] = min(values, key=labkit.EFFORT_ORDER.index)
        elif key == "availableModels" and "availableModels" in (layers.get("managed") or {}):
            settings[key] = layers["managed"]["availableModels"]
        elif isinstance(values[0], list):
            settings[key] = _merge(values)
        else:
            settings[key] = values[0]
    return settings


def decision(settings: dict, action: str) -> str:
    rules = settings.get("permissions", {})
    for kind in ("deny", "ask", "allow"):
        if any(labkit.matches(rule, action) for rule in rules.get(kind, [])):
            return kind
    return "ask"


if __name__ == "__main__":
    labkit.report_lab5(sys.modules[__name__])
