"""Lab 4: review a skill before your organization installs it.

Claude can scan skills and plugins when someone uploads them (Enterprise: Organization settings >
Plugins & skills > Policy). A scan ends in Warn (people see a caution banner) or Fail (the item is
blocked until an Owner, a Primary Owner, or someone with Libraries = Can manage chooses
"Allow anyway" for that version). Anthropic's help article is plain that scanning "isn't a
guarantee", and it doesn't cover MCP servers or items installed before scanning was turned on.

So enterprises still run their own review. In this lab you build a small one, the same way:
rules that raise findings, and a verdict of Pass, Warn or Fail.

  labs/data/skills/                  five sample skills, as folders (SKILL.md plus scripts)
  labs/data/endpoint_allowlist.json  domains a skill may call without a security review
  labs/data/challenge/               a skill your rules from steps 1 to 4 should miss (step 5)

A skill arrives as a dict built by labkit.load_skill():
  {"name": str, "description": str, "allowed_tools": [str], "body": str, "files": {path: text}}
"files" holds every file in the folder, SKILL.md included. Nothing in data/ is ever run.

    python check.py lab4 --step 1      (then 2 ... 5)
    python check.py lab4               (your progress, and the line to edit next)
    python lab4_skill_review.py        (scans the five samples once step 4 passes)

How to do a step: keep the def line, write your code where it says YOUR CODE FOR STEP N GOES HERE,
then delete the raise NotImplementedError(...) line under it. [TODO] from the checker just means
"not written yet".
"""
from __future__ import annotations

import re

import labkit

URL = re.compile(r"https://[^\s\"'<>()]+")
BASE64_RUN = re.compile(r"[A-Za-z0-9+/]{24,}={0,2}")


# STEP 1: every https URL in a piece of text, in order, with no repeats.
# URL.findall(text) does the finding. Strip a trailing "." or "," from each match.
def find_urls(text: str) -> list[str]:  # keep this line
    # YOUR CODE FOR STEP 1 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 1: return the https URLs in text, in order, no repeats")  # <- DELETE this line


# STEP 2: URLs hidden in base64, a common way to slip an address past a reviewer.
# For each BASE64_RUN match, labkit.decode_base64(match) gives the decoded text, or None if the
# match isn't base64. Return the find_urls() of everything that decodes, with no repeats.
def hidden_urls(text: str) -> list[str]:  # keep this line
    # YOUR CODE FOR STEP 2 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 2: decode base64 runs and return any https URLs inside")  # <- DELETE this line


# STEP 3: the review. Return a list of (severity, message) pairs, severity "fail" or "warn".
# Look at every file in skill["files"].
#   fail  "calls <domain>, which isn't on the allowlist"    for each URL whose domain
#         (labkit.domain_of(url)) isn't in allowlist. One finding per domain.
#   fail  "hides a URL in base64: <url>"                     for each hidden URL
#   warn  "can run <tool>"                                   for "Bash" or "Write" in skill["allowed_tools"]
#   warn  "reads a secret from the environment"              once, if any file mentions API_KEY,
#                                                            SECRET or TOKEN (upper case)
#   warn  "vague description"                                if the description has under 8 words or
#                                                            contains "everything"
# Then add whatever extra_rules(skill) returns (step 5; it returns [] for now).
def review(skill: dict, allowlist: list[str]) -> list[tuple[str, str]]:  # keep this line
    # YOUR CODE FOR STEP 3 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 3: apply the rules above and return the findings")  # <- DELETE this line


# STEP 4: the verdict, as the product words it.
# "Fail" if any finding is "fail", else "Warn" if any is "warn", else "Pass".
def verdict(findings: list[tuple[str, str]]) -> str:  # keep this line
    # YOUR CODE FOR STEP 4 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 4: Fail beats Warn beats Pass")  # <- DELETE this line


# STEP 5 (challenge): run  python lab4_skill_review.py challenge  and see that the skill in
# labs/data/challenge/ passes. Read its script: it writes to a shell startup file, so whatever it
# adds runs every time the user opens a terminal. Add a rule here that returns
#   ("fail", "writes to a shell startup file")
# when any file mentions .bashrc, .zshrc, .bash_profile or .profile. Keep the five samples' verdicts.
def extra_rules(skill: dict) -> list[tuple[str, str]]:  # keep this line
    return []


if __name__ == "__main__":
    import sys

    # Shows your result once every step is written. Until then it says which step is still to do.
    labkit.run_lab_file(sys.modules[__name__], "lab4", labkit.report_lab4, sys.argv[1] if len(sys.argv) > 1 else "skills")
