"""Lab 2: who gets what? Build the access rules of a Claude Enterprise organization.

In the admin console you never see the rules written down: you flip toggles, assign roles to
groups and set limits, and then someone asks "why can't Priya use Claude Code?". Writing the rules
as code is the fastest way to understand them. labs/data/org_acme.json is a small organization.

The rules (from Anthropic's help article "Set up role-based permissions on Enterprise plans"):
  1. The organization toggle is the ceiling. A feature that is off for the org is off for everyone.
  2. Built-in roles (User, Owner, Primary Owner) get every feature the org has turned on.
  3. A member with role "Custom" gets ONLY what the roles of their groups grant. Grants add up:
     if any role grants a feature, the member has it. A role can't take away another role's grant.
  4. Connectors: the most permissive grant across the member's roles applies, but it can never be
     more permissive than the org-wide connector policy. No grant at all means blocked.
  5. Spend: a member's own limit overrides their group limit, higher or lower. The org limit is a
     hard ceiling over everything.

Work through the steps, checking each one:

    python check.py lab2 --step 1      (then 2 ... 6)
    python check.py lab2               (your progress, and the line to edit next)
    python lab2_governance.py          (prints an access matrix once step 5 passes)

How to do a step: keep the def line, write your code where it says YOUR CODE FOR STEP N GOES HERE,
then delete the raise NotImplementedError(...) line under it. [TODO] from the checker just means
"not written yet".
"""
from __future__ import annotations

import labkit

BUILT_IN = {"User", "Owner", "Primary Owner"}


# STEP 1: list a member's custom roles.
# org["members"][name]["groups"] lists group names; org["groups"][group]["roles"] lists role names.
# Return a sorted list with no duplicates. Built-in members (no groups) return [].
def roles_of(org: dict, name: str) -> list[str]:  # keep this line
    # YOUR CODE FOR STEP 1 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 1: collect the roles of every group the member is in")  # <- DELETE this line


# STEP 2: does this member have this feature (for example "claude_code")?
# Apply rules 1, 2 and 3 above, in that order.
def has_feature(org: dict, name: str, feature: str) -> bool:  # keep this line
    # YOUR CODE FOR STEP 2 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 2: org ceiling first, then built-in roles, then the union of custom roles")  # <- DELETE this line


# STEP 3: the connector policy that applies: "blocked", "always_ask" or "always_allow".
# labkit.CONNECTOR_ORDER lists them from least to most permissive; use .index() to compare.
# A connector missing from org["org"]["connectors"] counts as blocked.
# Built-in members get the org policy. Custom members: rule 4.
def connector_policy(org: dict, name: str, connector: str) -> str:  # keep this line
    # YOUR CODE FOR STEP 3 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 3: most permissive role grant, capped at the org policy")  # <- DELETE this line


# STEP 4: admin access to an area such as "Billing": "none", "view" or "manage".
# Owner and Primary Owner: "manage" everywhere. User: "none". Custom: the highest level any of
# their roles grants (a role's "permissions" dict); missing means "none". Use labkit.ACCESS_ORDER.
def admin_access(org: dict, name: str, area: str) -> str:  # keep this line
    # YOUR CODE FOR STEP 4 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 4: owners manage everything, custom roles take the highest grant")  # <- DELETE this line


# STEP 5: the member's monthly spend limit in USD.
# Own limit if they have one (rule 5). Otherwise the group limit; if several of their groups set
# one, this lab uses the lowest. Otherwise the org limit. Never above the org limit.
def spend_limit(org: dict, name: str) -> float:  # keep this line
    # YOUR CODE FOR STEP 5 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 5: own limit, else group limit, capped by the org limit")  # <- DELETE this line


# STEP 6 is not code. Open labs/data/rollout_design.json and fix the design until
#     python check.py lab2 --step 6
# passes. It checks the design against the Workshop 5 requirements and says which one fails.


if __name__ == "__main__":
    import sys

    # Shows your result once every step is written. Until then it says which step is still to do.
    labkit.run_lab_file(sys.modules[__name__], "lab2", labkit.report_lab2, labkit.load_json("org_acme.json"))
