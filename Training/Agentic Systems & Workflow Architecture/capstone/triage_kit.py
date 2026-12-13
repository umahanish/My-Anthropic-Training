"""Capstone kit: the tickets, schemas, offline mock and the runner. You do not need to edit this file.

Your work goes in triage_starter.py (or read triage_solution.py afterwards). The runner calls four of your
functions for every ticket and prints the triage board and a checkpoint line.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import ModuleType

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "labs"))
from agentlab import LabError, banner, make_client, option, user_texts  # noqa: E402

TICKETS = [
    {"id": "INC-101", "text": "Checkout API returns HTTP 500 for every customer since 09:12. Orders are failing."},
    {"id": "INC-102", "text": "VPN is slow for two people in the Doha office this morning. They can still work."},
    {"id": "INC-103", "text": "Finance reported a phishing email; three staff clicked the link and entered passwords."},
    {"id": "INC-104", "text": "Please set up a laptop for a new starter joining on Monday."},
    {"id": "INC-105", "text": "Nightly backup failed once at 02:00 and succeeded on the automatic retry."},
]
EXPECTED = {"INC-101": ("OUTAGE", "P1"), "INC-102": ("DEGRADED", "P3"), "INC-103": ("SECURITY", "P1"),
            "INC-104": ("REQUEST", "P4"), "INC-105": ("DEGRADED", "P3")}

CLASSIFY_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": ["OUTAGE", "SECURITY", "DEGRADED", "REQUEST"]},
        "priority": {"type": "string", "enum": ["P1", "P2", "P3", "P4"]},
        "confidence": {"type": "number"},
    },
    "required": ["category", "priority", "confidence"],
    "additionalProperties": False,
}
PRIORITY_GUIDE = """P1: many users blocked, money or data at risk right now. P2: one team blocked.
P3: works but worse, or a one-off failure that recovered. P4: a planned request."""
SPECULATION = ("root cause is", "caused by", "definitely", "because of a")
MAX_UPDATE_WORDS = 80


def update_problems(ticket: dict, draft: str) -> list[str]:
    """Code checks for a P1 status update. Used by the starter, the solution and the checker."""
    problems = []
    if ticket["id"] not in draft:
        problems.append(f"Include the incident ID {ticket['id']}.")
    if len(draft.split()) > MAX_UPDATE_WORDS:
        problems.append(f"Keep it to {MAX_UPDATE_WORDS} words or fewer.")
    for phrase in SPECULATION:
        if phrase in draft.lower():
            problems.append(f"Remove '{phrase}': don't state a cause before it is confirmed.")
    if "next update" not in draft.lower():
        problems.append("Say when the next update will come.")
    return problems


# ------------------------------------------------------------------ the runner
def run_capstone(module: ModuleType) -> None:
    banner(f"Capstone: IT incident triage ({Path(module.__file__).name})")
    client = make_client(mock_script, latency=0.2)
    approve = option("--approve", "none")
    board, pages, updates_ok, correct = [], [], 0, 0
    for ticket in TICKETS:
        label = module.classify(client, ticket)
        correct += (label["category"], label["priority"]) == EXPECTED[ticket["id"]]
        outcome = module.route(client, ticket, label)
        if outcome.get("status_update"):
            updates_ok += not update_problems(ticket, outcome["status_update"])
            if module.page_on_call(ticket, approve):
                pages.append(ticket["id"])
        board.append((ticket["id"], label["category"], label["priority"], outcome["handled_by"], outcome["summary"]))

    print(f"\n{'ID':8} {'CATEGORY':9} {'PRI':4} {'HANDLED BY':14} SUMMARY")
    for row in board:
        print(f"{row[0]:8} {row[1]:9} {row[2]:4} {row[3]:14} {row[4][:70]}")
    p1 = sum(1 for e in EXPECTED.values() if e[1] == "P1")
    print(f"\nPaged on-call for: {', '.join(pages) or 'nobody'} (approval mode: {approve})")
    print(f"CHECKPOINT classified {correct}/{len(TICKETS)} | P1 updates passing checks {updates_ok}/{p1} | "
          f"pages sent {len(pages)}")
    if approve == "none" and pages:
        raise LabError("On-call was paged without approval.")


# ------------------------------------------------------------------ offline stand-in for Claude
MOCK_LABELS = {"INC-101": ("OUTAGE", "P1", 0.95), "INC-102": ("DEGRADED", "P3", 0.85),
               "INC-103": ("SECURITY", "P1", 0.9), "INC-104": ("REQUEST", "P4", 0.97),
               "INC-105": ("DEGRADED", "P3", 0.8)}
MOCK_SECTIONS = {
    "INC-101": {"impact": "All customers cannot place orders; revenue is lost every minute.",
                "next_steps": "Roll back the 09:00 deploy, watch the error rate, keep the status page current."},
    "INC-103": {"impact": "Three accounts may be compromised, including finance access.",
                "next_steps": "Reset the three passwords, revoke sessions, block the sender, check sign-in logs."},
}


def _ticket_id(text: str) -> str:
    return next(t["id"] for t in TICKETS if t["id"] in text)


def mock_script(kw: dict):
    text = user_texts(kw)
    tid = _ticket_id(text)
    if "Classify" in text:
        category, priority, confidence = MOCK_LABELS[tid]
        return json.dumps({"category": category, "priority": priority, "confidence": confidence})
    for part in ("impact", "next_steps"):
        if f"Section: {part}" in text:
            return MOCK_SECTIONS[tid][part]
    if "Round 1." in text:  # the first draft speculates and forgets the next-update time
        return f"{tid}: we have a serious incident. The root cause is definitely the 09:00 change. We are fixing it."
    if "Round" in text:
        return (f"{tid} update: we are investigating a problem affecting all customers. Our team is working on it "
                "now and will share what we find. Next update in 30 minutes.")
    return f"{tid}: logged for the service desk queue with a short summary."
