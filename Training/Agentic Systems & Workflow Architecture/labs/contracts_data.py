"""The course's five vendor contracts, and the risk rule every lab is checked against.

The answer key is computed here in plain Python. A lab asks Claude, then compares
Claude's answer with this ground truth, so you can see when a pattern helps.
"""
from __future__ import annotations

from datetime import date, timedelta

from agentlab import TODAY

# vendor | reference | end date | notice days | auto-renews | annual value (USD) | category
_TABLE = """
Nimbus Cloud Services         | NCS-2025-0142 | 2026-09-25 | 30 | yes | 63000 | cloud hosting
BrightPath Security Solutions | BPS-2025-0087 | 2026-10-10 | 45 | yes | 24000 | security
Vertex Networking Group       | VNG-2025-0219 | 2026-11-05 | 60 | yes | 19500 | networking
Alderwood Office Supplies     | AOS-2025-0033 | 2026-12-15 | 60 | yes |  4200 | office supplies
Fixed-Term Consulting LLC     | FTC-2025-0061 | 2026-09-20 |  0 | no  | 47000 | consulting
"""


def _parse(table: str) -> list[dict]:
    rows = []
    for line in table.strip().splitlines():
        vendor, ref, end, notice, renews, value, category = (cell.strip() for cell in line.split("|"))
        rows.append({"vendor": vendor, "ref": ref, "end": end, "notice_days": int(notice),
                     "auto_renews": renews == "yes", "annual_value": int(value), "category": category})
    return rows


CONTRACTS = _parse(_TABLE)

RISK_RULE = """Renewal risk rule (apply exactly):
- cancellation deadline = end date minus notice days
- days left = cancellation deadline minus today, in calendar days
- does not auto-renew -> LOW
- auto-renews and days left <= 30 (including a missed deadline) -> HIGH
- auto-renews and days left 31 to 60 -> MEDIUM
- otherwise -> LOW"""


def find(text: str) -> dict | None:
    """The contract a piece of text mentions (by vendor name, first word or reference)."""
    lowered = text.lower()
    for c in CONTRACTS:
        if c["vendor"].lower() in lowered or c["ref"].lower() in lowered:
            return c
    for c in CONTRACTS:
        if c["vendor"].split()[0].lower() in lowered:
            return c
    return None


def deadline(c: dict) -> date:
    return date.fromisoformat(c["end"]) - timedelta(days=c["notice_days"])


def days_left(c: dict, today: str = TODAY) -> int:
    return (deadline(c) - date.fromisoformat(today)).days


def risk(c: dict, today: str = TODAY) -> str:
    if not c["auto_renews"]:
        return "LOW"
    left = days_left(c, today)
    if left <= 30:
        return "HIGH"
    return "MEDIUM" if left <= 60 else "LOW"


def describe(c: dict) -> str:
    """One line a model can read."""
    terms = (f"auto-renews unless cancelled {c['notice_days']} days before the end date"
             if c["auto_renews"] else "fixed term, does not auto-renew")
    return f"{c['vendor']} (ref {c['ref']}, {c['category']}): ends {c['end']}, {terms}, ${c['annual_value']:,} a year."


def record(c: dict) -> dict:
    """The contract as a tool would return it (JSON-friendly)."""
    return {**c, "cancellation_deadline": deadline(c).isoformat() if c["auto_renews"] else None}
