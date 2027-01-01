"""Lab 3: Ask Your Org, built small. Why enterprise search shows each person different answers.

Claude's enterprise search ("Ask Your Org", Team and Enterprise plans) searches the tools an Owner
connects: documents, chat, email. Anthropic's help article says results are permission-aware:
"You only see search results from data you have permission to access in the original systems",
because each person signs in to each connector with their own account. The exception: a custom
connector that uses one shared credential, where "results reflect what that credential can access".

This lab builds that rule and then shows what a shared credential does.
  labs/data/knowledge_sources.json   documents in four sources, and who may read each one
  labs/data/search_connectors.json   how each source is connected (you edit this in step 5)

    python check.py lab3 --step 1      (then 2 ... 5)
    python check.py lab3               (your progress, and the line to edit next)
    python lab3_enterprise_search.py   (runs sample questions for three people once step 4 passes)

How to do a step: keep the def line, write your code where it says YOUR CODE FOR STEP N GOES HERE,
then delete the raise NotImplementedError(...) line under it. [TODO] from the checker just means
"not written yet".
"""
from __future__ import annotations

import labkit

SOURCES = labkit.load_json("knowledge_sources.json")


# STEP 1: a tiny relevance score.
# Count how many distinct query words appear in the document's title + text.
# A "word" here: lowercased, punctuation stripped with  word.strip(".,:;!?#"), 3 letters or more,
# and not in labkit.STOPWORDS ("the", "how", ...). "Nimbus renewal" against a doc that mentions
# both words scores 2.
def score(query: str, doc: dict) -> int:  # keep this line
    # YOUR CODE FOR STEP 1 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 1: count query words found in title + text")  # <- DELETE this line


# STEP 2: can this identity read this document in the source system?
# identity is a (name, groups) pair. doc["readers"] lists group names or user names.
def can_read(identity: tuple[str, list[str]], doc: dict) -> bool:  # keep this line
    # YOUR CODE FOR STEP 2 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 2: True if the name or any group is in doc['readers']")  # <- DELETE this line


# STEP 3: which identity does the search use for this person in this source?
# connectors[source]["auth"] == "per_user"          -> the person:  (user, SOURCES["users"][user]["groups"])
# connectors[source]["auth"] == "shared_credential" -> the service account:
#     (connectors[source]["service_account"], connectors[source]["service_account_groups"])
def identity_for(user: str, source: str, connectors: dict) -> tuple[str, list[str]]:  # keep this line
    # YOUR CODE FOR STEP 3 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 3: the person for per_user, the service account for shared_credential")  # <- DELETE this line


# STEP 4: the search itself.
# Return the ids of documents that score above 0 AND that identity_for(user, doc source) can read,
# best score first (ties: by id, A to Z), at most `top` of them.
def ask_your_org(user: str, query: str, connectors: dict, top: int = 5) -> list[str]:  # keep this line
    # YOUR CODE FOR STEP 4 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 4: score, filter by can_read with the right identity, sort, cut")  # <- DELETE this line


# STEP 5 is a configuration fix, not code. Run  python lab3_enterprise_search.py  and look at what
# sam (all-staff only) gets for "salary bands". Then fix labs/data/search_connectors.json so the
# leak stops, and run  python check.py lab3 --step 5


if __name__ == "__main__":
    import sys

    # Shows your result once every step is written. Until then it says which step is still to do.
    labkit.run_lab_file(sys.modules[__name__], "lab3", labkit.report_lab3)
