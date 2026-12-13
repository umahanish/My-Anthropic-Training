"""Lab 6: evaluator-optimizer. One call writes, another judges, and the feedback goes back until it passes.

    task -> generator writes a draft
         -> evaluator, part 1: checks in code (cheap, exact, never wrong about what they test)
         -> evaluator, part 2: a model grades against a rubric (for what code can't judge, like tone)
         -> pass? stop.  fail? send the feedback to the generator and try again, at most N rounds

Use it when you can say clearly what "good" looks like and a first draft is often not quite there.
The round limit is a stop condition: without it a picky grader can loop forever.

Run
    python lab6_evaluator_optimizer.py --mock
    python lab6_evaluator_optimizer.py
Try
    python lab6_evaluator_optimizer.py --mock --rounds 1   # stop after one round: the draft is not good enough yet
"""
from __future__ import annotations

import json
import re

from agentlab import SMART, LabError, ask, banner, json_of, make_client, option, run, text_of, user_texts
from contracts_data import find

CONTRACT = find("Nimbus")
TASK = (f"Write the email that tells {CONTRACT['vendor']} we will not renew contract {CONTRACT['ref']}. "
        f"The current term ends on {CONTRACT['end']}. Ask them to confirm in writing. Sign it 'Priya Shah, Procurement'.")
END_DATE_FORMS = ("2026-09-25", "25 September 2026", "September 25, 2026")
BANNED = ("reconsider", "discount", "might renew", "may renew", "open to", "let us know if you can")
MAX_WORDS = 150

RUBRIC = """Grade the email. It passes only if every point holds:
1. It says plainly, in the first two sentences, that we will not renew.
2. It is polite and professional, with no blame.
3. It asks the vendor to confirm in writing.
4. It invents nothing: no new dates, amounts or promises beyond the task.
Give one short, specific feedback line for each point that fails."""
GRADE_SCHEMA = {
    "type": "object",
    "properties": {"pass": {"type": "boolean"}, "feedback": {"type": "array", "items": {"type": "string"}}},
    "required": ["pass", "feedback"],
    "additionalProperties": False,
}


def code_checks(draft: str) -> list[str]:
    """Exact checks. Each returns a problem in words the generator can act on."""
    problems = []
    if CONTRACT["ref"] not in draft:
        problems.append(f"Quote the contract reference {CONTRACT['ref']} exactly.")
    if not any(form in draft for form in END_DATE_FORMS):
        problems.append(f"State the end date of the term ({END_DATE_FORMS[1]}).")
    words = len(draft.split())
    if words > MAX_WORDS:
        problems.append(f"Cut it to {MAX_WORDS} words or fewer (it has {words}).")
    for phrase in BANNED:
        if phrase in draft.lower():
            problems.append(f"Remove '{phrase}': the decision is final, so don't invite a counter-offer.")
    if re.search(r"\[[^\]]+\]", draft):
        problems.append("Replace every [placeholder] with real text.")
    return problems


def generate(client, round_no: int, previous: str, feedback: list[str]) -> str:
    prompt = f"Round {round_no}.\n<task>{TASK}</task>"
    if previous:
        notes = "\n".join(f"- {f}" for f in feedback)
        prompt += f"\n<previous_draft>{previous}</previous_draft>\n<feedback>\n{notes}\n</feedback>\nFix every point."
    prompt += "\nReply with the email only: a Subject line, then the body."
    return text_of(ask(client, model=SMART, label=f"generate r{round_no}", max_tokens=2000,
                       messages=[{"role": "user", "content": prompt}]))


def grade(client, draft: str, round_no: int) -> dict:
    return json_of(ask(client, model=SMART, schema=GRADE_SCHEMA, label=f"grade r{round_no}",
                       system="You are a strict reviewer of business email.",
                       messages=[{"role": "user", "content": f"{RUBRIC}\n<task>{TASK}</task>\n<email>{draft}</email>"}]))


def evaluate(client, draft: str, round_no: int) -> list[str]:
    """Code checks first (cheap and exact); the model grader only runs if they all pass."""
    feedback = code_checks(draft)
    if feedback:
        print("Code checks FAILED (no grader call needed):")
    else:
        verdict = grade(client, draft, round_no)
        feedback = [] if verdict["pass"] else verdict["feedback"] or ["The grader failed it without a reason."]
        print("Code checks passed. Grader: " + ("FAIL" if feedback else "PASS"))
    for line in feedback:
        print(f"  - {line}")
    print()
    return feedback


def main() -> None:
    banner("Lab 6: evaluator-optimizer")
    client = make_client(mock_script, latency=0.3)
    rounds = int(option("--rounds", "3"))
    draft, feedback, used = "", [], 0
    while used < rounds:
        used += 1
        draft = generate(client, used, draft, feedback)
        print(f"--- Round {used} draft ({len(draft.split())} words)\n{draft}\n")
        feedback = evaluate(client, draft, used)
        if not feedback:
            break
    passed = not feedback
    if not passed:
        print(f"STOPPED after {rounds} round(s) without a pass. A person should finish this draft.")
    print(f"CHECKPOINT passed: {'yes' if passed else 'no'} after {used} round(s) of at most {rounds}")
    if passed and code_checks(draft):
        raise LabError("A draft passed while a code check still fails.")


# ------------------------------------------------------------------ offline stand-in for Claude
MOCK_DRAFT_1 = """Subject: Our Nimbus contract

Dear Nimbus team,

We have reviewed our cloud hosting spend and have decided not to renew our agreement when the current term ends. \
We have valued the service. We would reconsider if you can offer a meaningful discount, so please send any proposal \
to [procurement email].

Priya Shah, Procurement"""
MOCK_DRAFT_2 = """Subject: Notice of non-renewal, contract NCS-2025-0142

Dear Nimbus Cloud Services team,

This email is our written notice that we will not renew contract NCS-2025-0142. The current term ends on \
25 September 2026, and we ask that the agreement end on that date.

Please confirm in writing that you have received this notice and that no renewal will take place.

Thank you for your service during the term.

Priya Shah, Procurement"""


def mock_script(kw: dict):
    text = user_texts(kw)
    if "<email>" in text:
        return json.dumps({"pass": True, "feedback": []})
    return MOCK_DRAFT_1 if "Round 1." in text else MOCK_DRAFT_2


if __name__ == "__main__":
    run(main)
