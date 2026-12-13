"""Lab 5 (stretch): what Claude Code actually does when IT, the repo and the developer disagree.

Claude Code reads settings from several scopes. From highest precedence to lowest:
  managed (IT, deployed to the machine) > command line (--settings) > local project
  (.claude/settings.local.json) > shared project (.claude/settings.json) > user (~/.claude/settings.json)

The rules this lab builds (from the Claude Code settings docs, simplified for teaching):
  1. A plain value (a number, a string) comes from the highest-precedence scope that sets it.
  2. A list merges: every scope's items, highest precedence first, no repeats.
  3. availableModels: if managed settings set it, that list is used as is. It doesn't merge.
  4. maxEffortLevel: the lowest cap in any scope applies.
  5. Permission rules (allow, ask, deny) merge across scopes, unless managed settings set
     "allowManagedPermissionRulesOnly": true. Then only the managed rules count.
  6. For an action, a matching deny rule wins, then ask, then allow. No match means Claude asks.

  labs/data/settings_layers.json               one developer's settings, by scope
  labs/data/engineering_managed_settings.json  a managed settings file you fix in step 5

    python check.py lab5 --step 1      (then 2 ... 5)
    python lab5_managed_settings.py    (prints the effective settings once step 4 passes)
"""
from __future__ import annotations

import labkit

# layers is a dict like {"managed": {...}, "command_line": {...}, "local": {...}, ...}.
# A scope can be missing or empty. labkit.PRECEDENCE lists the scope names, highest first.


# STEP 1: rule 1. The value of `key` from the highest-precedence scope that sets it, or None.
def layer_value(layers: dict, key: str):
    raise NotImplementedError("STEP 1: walk labkit.PRECEDENCE and return the first value found")


# STEP 2: rule 5. The merged permission rules of one kind ("allow", "ask" or "deny"), highest
# precedence first, no repeats. A scope's rules are at layers[scope]["permissions"][kind].
def merged_rules(layers: dict, kind: str) -> list[str]:
    raise NotImplementedError("STEP 2: merge the rules, or only managed ones if managed says so")


# STEP 3: rules 1 to 5 together. Return a dict with every top-level key any scope sets.
#   "permissions": {"allow": [...], "ask": [...], "deny": [...]} from merged_rules (all three kinds),
#                  plus any other permissions keys (such as disableBypassPermissionsMode) by rule 1
#   "availableModels": rule 3          "maxEffortLevel": rule 4 (labkit.EFFORT_ORDER, low to max)
#   any other list: rule 2             anything else: rule 1
def effective_settings(layers: dict) -> dict:
    raise NotImplementedError("STEP 3: build the effective settings dict")


# STEP 4: rule 6. "deny", "ask" or "allow" for an action such as "Bash(npm test)".
# labkit.matches(rule, action) says whether a rule covers an action.
def decision(settings: dict, action: str) -> str:
    raise NotImplementedError("STEP 4: deny beats ask beats allow; no match means ask")


# STEP 5 is a file, not code. Edit labs/data/engineering_managed_settings.json until it meets the
# engineering policy in labs/README.md (Lab 5), then run  python check.py lab5 --step 5


if __name__ == "__main__":
    import sys

    labkit.report_lab5(sys.modules[__name__])
