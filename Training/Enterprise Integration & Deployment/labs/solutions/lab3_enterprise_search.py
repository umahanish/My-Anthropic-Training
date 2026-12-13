"""Lab 3 reference solution (trainers). Students: try the lab first."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so labkit imports when run directly

import labkit  # noqa: E402

SOURCES = labkit.load_json("knowledge_sources.json")


def _words(text: str) -> set[str]:
    words = {w.strip(".,:;!?#") for w in text.lower().split()}
    return {w for w in words if len(w) >= 3 and w not in labkit.STOPWORDS}


def score(query: str, doc: dict) -> int:
    return len(_words(query) & _words(doc["title"] + " " + doc["text"]))


def can_read(identity: tuple[str, list[str]], doc: dict) -> bool:
    name, groups = identity
    return name in doc["readers"] or any(g in doc["readers"] for g in groups)


def identity_for(user: str, source: str, connectors: dict) -> tuple[str, list[str]]:
    conn = connectors[source]
    if conn["auth"] == "shared_credential":
        return conn["service_account"], conn["service_account_groups"]
    return user, SOURCES["users"][user]["groups"]


def ask_your_org(user: str, query: str, connectors: dict, top: int = 5) -> list[str]:
    hits = [(score(query, d), d["id"]) for d in SOURCES["documents"]
            if score(query, d) > 0 and can_read(identity_for(user, d["source"], connectors), d)]
    hits.sort(key=lambda h: (-h[0], h[1]))
    return [doc_id for _, doc_id in hits[:top]]


if __name__ == "__main__":
    labkit.report_lab3(sys.modules[__name__])
