"""Lab 2: prompt chaining with a gate. Small steps, each checked before the next one runs.

The chain
    Step 1 (Claude, fast model)  messy notes -> structured JSON          (extract)
    GATE   (plain code)          is every record complete and valid?      (stop early if not)
    Step 2 (plain code)          compute deadlines and risk               (maths belongs in code)
    Step 3 (Claude, smart model) write a short summary for the manager    (language belongs in the model)

Run
    python lab2_prompt_chaining.py --mock
    python lab2_prompt_chaining.py
Try
    python lab2_prompt_chaining.py --mock --bad-input   # one note has no real date: the gate stops the chain
"""
from __future__ import annotations

import json
from datetime import date

from agentlab import FAST, SMART, TODAY, LabError, ask, banner, flag, json_of, make_client, run, text_of, user_texts
from contracts_data import CONTRACTS, find, risk

NOTES = """\
- Nimbus Cloud Services (hosting): signed for a year, ends 25 Sep 2026. Renews by itself; we must give 30 days' notice.
- BrightPath Security: term finishes 2026-10-10, rolls over automatically unless we cancel 45 days ahead.
- Vertex Networking Group: contract end 5 November 2026, auto-renewal, 60-day notice period.
- Alderwood Office Supplies: ends Dec 15 2026; auto-renews; notice 60 days.
- Fixed-Term Consulting LLC: fixed engagement ending 20/09/2026, does NOT renew, no notice needed."""

BAD_NOTE = "- Vertex Networking Group: renews sometime in the autumn, notice period is in the PDF somewhere."

EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {
        "contracts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "vendor": {"type": "string"},
                    "end_date": {"type": "string", "description": "YYYY-MM-DD, or 'unknown'"},
                    "notice_days": {"type": "integer"},
                    "auto_renews": {"type": "boolean"},
                },
                "required": ["vendor", "end_date", "notice_days", "auto_renews"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["contracts"],
    "additionalProperties": False,
}


def notes() -> str:
    if not flag("--bad-input"):
        return NOTES
    return "\n".join(BAD_NOTE if line.startswith("- Vertex") else line for line in NOTES.splitlines())


def step1_extract(client) -> list[dict]:
    response = ask(client, model=FAST, schema=EXTRACT_SCHEMA, label="step 1 extract", messages=[{
        "role": "user",
        "content": "Extract one record per contract from these notes. Write dates as YYYY-MM-DD. "
                   "If a value is not stated, use 'unknown' for dates and 0 for numbers; never invent one.\n"
                   f"<notes>\n{notes()}\n</notes>"}])
    return json_of(response)["contracts"]


def gate_problems(records: list[dict]) -> list[str]:
    """Plain-code checks. Each problem names the record and the field."""
    problems = [] if len(records) == len(CONTRACTS) else [f"expected {len(CONTRACTS)} records, got {len(records)}"]
    for r in records:
        try:
            date.fromisoformat(r["end_date"])
        except ValueError:
            problems.append(f"{r['vendor']}: end_date {r['end_date']!r} is not a YYYY-MM-DD date")
        if not 0 <= r["notice_days"] <= 365:
            problems.append(f"{r['vendor']}: notice_days {r['notice_days']} is out of range")
        if find(r["vendor"]) is None:
            problems.append(f"{r['vendor']}: not a vendor we hold a contract with")
    return problems


def step2_compute(records: list[dict]) -> list[dict]:
    rows = []
    for r in records:
        c = {"end": r["end_date"], "notice_days": r["notice_days"], "auto_renews": r["auto_renews"]}
        rows.append({"vendor": r["vendor"], "risk": risk(c), "end": r["end_date"]})
    return rows


def step3_summarise(client, rows: list[dict]) -> str:
    response = ask(client, model=SMART, label="step 3 summary", messages=[{
        "role": "user",
        "content": f"Today is {TODAY}. Write a 3-sentence renewal summary for an IT manager, HIGH risk first. "
                   f"Use only these computed facts:\n{json.dumps(rows, indent=1)}"}])
    return text_of(response)


def main() -> None:
    banner("Lab 2: prompt chaining with a gate")
    client = make_client(mock_script)
    records = step1_extract(client)
    print("Step 1 extracted:")
    for r in records:
        print(f"  {r['vendor']:30} end={r['end_date']:10} notice={r['notice_days']:>3} auto_renews={r['auto_renews']}")
    problems = gate_problems(records)
    if problems:
        print("\nGATE FAILED, stopping before step 2 (no more tokens spent):")
        for p in problems:
            print(f"  - {p}")
        return
    print("\nGATE PASSED: all records complete and valid")
    rows = step2_compute(records)
    print("\nStep 2 computed in code:")
    correct = 0
    for row in rows:
        truth = risk(find(row["vendor"]))
        correct += row["risk"] == truth
        print(f"  {row['vendor']:30} {row['risk']:6} (answer key {truth})")
    print(f"\nStep 3 summary:\n{step3_summarise(client, rows)}\n")
    print(f"CHECKPOINT risk labels correct: {correct}/{len(rows)}")
    if correct != len(rows):
        raise LabError("Some risk labels differ from the answer key. Compare step 1's dates with the notes.")


# ------------------------------------------------------------------ offline stand-in for Claude
def mock_script(kw: dict):
    if "output_config" in kw and "format" in kw["output_config"]:
        text = user_texts(kw)
        out = []
        for c in CONTRACTS:
            vague = c["vendor"].startswith("Vertex") and "autumn" in text
            out.append({"vendor": c["vendor"], "end_date": "unknown" if vague else c["end"],
                        "notice_days": 0 if vague else c["notice_days"], "auto_renews": c["auto_renews"]})
        return json.dumps({"contracts": out})
    return ("Nimbus Cloud Services and BrightPath Security are HIGH risk: both cancellation deadlines fall on "
            "26 August, 25 days away. Vertex Networking is MEDIUM risk with a 6 September deadline. "
            "Alderwood and Fixed-Term Consulting are LOW risk and need no action this month.")


if __name__ == "__main__":
    run(main)
