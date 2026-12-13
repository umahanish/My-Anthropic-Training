"""Lab 2 reference solution (trainers). Students: try the lab first."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so labkit imports when run directly

from labkit import ACCESS_ORDER, CONNECTOR_ORDER, load_json, report_lab2  # noqa: E402

BUILT_IN = {"User", "Owner", "Primary Owner"}


def roles_of(org: dict, name: str) -> list[str]:
    member = org["members"][name]
    return sorted({r for g in member.get("groups", []) for r in org["groups"][g]["roles"]})


def has_feature(org: dict, name: str, feature: str) -> bool:
    if not org["org"]["features"].get(feature, False):
        return False
    if org["members"][name]["role"] in BUILT_IN:
        return True
    return any(feature in org["roles"][r]["capabilities"] for r in roles_of(org, name))


def connector_policy(org: dict, name: str, connector: str) -> str:
    ceiling = org["org"]["connectors"].get(connector, "blocked")
    if org["members"][name]["role"] in BUILT_IN:
        return ceiling
    grants = [org["roles"][r]["connectors"][connector]
              for r in roles_of(org, name) if connector in org["roles"][r]["connectors"]]
    if not grants:
        return "blocked"
    best = max(grants, key=CONNECTOR_ORDER.index)
    return min(best, ceiling, key=CONNECTOR_ORDER.index)


def admin_access(org: dict, name: str, area: str) -> str:
    role = org["members"][name]["role"]
    if role in {"Owner", "Primary Owner"}:
        return "manage"
    if role == "User":
        return "none"
    levels = [org["roles"][r]["permissions"].get(area, "none") for r in roles_of(org, name)]
    return max(levels, key=ACCESS_ORDER.index, default="none")


def spend_limit(org: dict, name: str) -> float:
    ceiling = org["org"]["spend_limit_usd"]
    member = org["members"][name]
    if "spend_limit_usd" in member:
        own = member["spend_limit_usd"]
    else:
        group_limits = [org["groups"][g]["spend_limit_usd"] for g in member.get("groups", [])
                        if "spend_limit_usd" in org["groups"][g]]
        own = min(group_limits, default=ceiling)
    return min(own, ceiling)


if __name__ == "__main__":
    report_lab2(sys.modules[__name__], load_json("org_acme.json"))
