"""Lab 5: orchestrator-workers. A planner decides the subtasks at run time; workers do them in parallel.

    goal -> planner (smart model) -> plan as JSON
         -> GATE in code: known vendors only, at most N workers, no duplicates
         -> workers (fast model, in parallel), one per accepted subtask
         -> check each worker's numbers against the contract data
         -> synthesizer (smart model) writes one short brief

Unlike sectioning (Lab 4), nobody wrote the list of subtasks in advance: the planner chooses it.
That flexibility is why the gate matters: a planner can ask for work you have no data for.

Run
    python lab5_orchestrator_workers.py --mock
    python lab5_orchestrator_workers.py
Try
    python lab5_orchestrator_workers.py --mock --no-gate       # watch a worker invent a contract
    python lab5_orchestrator_workers.py --mock --max-workers 2 # the gate trims the plan
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor

from agentlab import FAST, SMART, TODAY, LabError, ask, banner, flag, json_of, make_client, option, run, text_of, user_texts
from contracts_data import CONTRACTS, RISK_RULE, days_left, deadline, describe, find, risk

GOAL = ("Before the budget meeting, brief me on every auto-renewing contract whose cancellation deadline falls "
        "in the next 60 days. Also check the Orion Data Systems contract.")

PLAN_SCHEMA = {
    "type": "object",
    "properties": {"tasks": {"type": "array", "items": {
        "type": "object",
        "properties": {"vendor": {"type": "string"}, "question": {"type": "string"}},
        "required": ["vendor", "question"],
        "additionalProperties": False,
    }}},
    "required": ["tasks"],
    "additionalProperties": False,
}
WORKER_SCHEMA = {
    "type": "object",
    "properties": {
        "vendor": {"type": "string"},
        "cancellation_deadline": {"type": "string", "description": "YYYY-MM-DD"},
        "days_left": {"type": "integer"},
        "risk": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW"]},
        "action": {"type": "string", "description": "one sentence: what to do next"},
    },
    "required": ["vendor", "cancellation_deadline", "days_left", "risk", "action"],
    "additionalProperties": False,
}


def plan(client) -> list[dict]:
    names = "\n".join(f"- {describe(c)}" for c in CONTRACTS)
    system = (f"You plan work for a contracts team. Today is {TODAY}. Split the goal into one subtask per vendor "
              "that needs a worker. Each question must be answerable from that vendor's contract alone.")
    response = ask(client, model=SMART, system=system, schema=PLAN_SCHEMA, effort="medium", label="planner",
                   messages=[{"role": "user", "content": f"<contracts>\n{names}\n</contracts>\n<goal>{GOAL}</goal>"}])
    return json_of(response)["tasks"]


def gate(tasks: list[dict], max_workers: int) -> tuple[list[tuple[dict, dict]], list[str]]:
    """Accept subtasks for contracts we hold, once each, up to max_workers. Return (accepted, rejected)."""
    accepted, rejected, seen = [], [], set()
    for task in tasks:
        contract = find(task["vendor"])
        if contract is None:
            rejected.append(f"{task['vendor']}: no contract on file")
        elif contract["vendor"] in seen:
            rejected.append(f"{task['vendor']}: duplicate")
        elif len(accepted) >= max_workers:
            rejected.append(f"{task['vendor']}: over the {max_workers}-worker limit")
        else:
            seen.add(contract["vendor"])
            accepted.append((task, contract))
    return accepted, rejected


def work(client, task: dict, contract: dict | None) -> dict:
    facts = describe(contract) if contract else "(no record found)"
    prompt = (f"Today is {TODAY}.\n{RISK_RULE}\n<contract>{facts}</contract>\n"
              f"<question>{task['question']}</question>\nWorker for: {task['vendor']}")
    return json_of(ask(client, model=FAST, schema=WORKER_SCHEMA, label=f"worker {task['vendor'][:12]}",
                       messages=[{"role": "user", "content": prompt}]))


def verify(result: dict, contract: dict | None) -> str:
    if contract is None:
        return "UNVERIFIED (no contract on file: every number here was made up)"
    expected = (deadline(contract).isoformat(), days_left(contract), risk(contract))
    got = (result["cancellation_deadline"], result["days_left"], result["risk"])
    return "ok" if got == expected else f"WRONG, expected {expected}"


def synthesize(client, results: list[dict], rejected: list[str]) -> str:
    payload = json.dumps({"findings": results, "not_done": rejected}, indent=1)
    response = ask(client, model=SMART, effort="low", label="synthesizer", max_tokens=2000,
                   messages=[{"role": "user", "content": "Write a brief of at most 120 words for a manager: most urgent "
                              f"first, then say plainly what could not be checked.\n<work>{payload}</work>"}])
    return text_of(response)


def main() -> None:
    banner("Lab 5: orchestrator-workers")
    client = make_client(mock_script, latency=0.5)
    max_workers = int(option("--max-workers", "4"))
    print(f"Goal: {GOAL}\n")

    tasks = plan(client)
    print("Planner's subtasks:")
    for t in tasks:
        print(f"  - {t['vendor']}: {t['question']}")

    if flag("--no-gate"):
        accepted, rejected = [(t, find(t["vendor"])) for t in tasks], []
        print("\nGATE SKIPPED (--no-gate)")
    else:
        accepted, rejected = gate(tasks, max_workers)
        print(f"\nGate: {len(accepted)} accepted, {len(rejected)} rejected")
        for r in rejected:
            print(f"  rejected  {r}")

    with ThreadPoolExecutor(max_workers=max(1, len(accepted))) as pool:
        results = list(pool.map(lambda pair: work(client, *pair), accepted))
    print("\nWorkers (checked against the contract data):")
    correct = 0
    for result, (_, contract) in zip(results, accepted):
        verdict = verify(result, contract)
        correct += verdict == "ok"
        print(f"  {result['vendor'][:30]:30} {result['cancellation_deadline']} {result['days_left']:>4} days "
              f"{result['risk']:6} {verdict}")

    print("\nBrief:\n" + synthesize(client, results, rejected))
    expected = {c["vendor"] for c in CONTRACTS if c["auto_renews"] and days_left(c) <= 60}
    planned = {c["vendor"] for _, c in accepted if c}
    print(f"\nCHECKPOINT gate rejected {len(rejected)} | workers correct {correct}/{len(accepted)} | "
          f"plan covers the 60-day contracts: {'yes' if expected <= planned else 'no'}")
    if not flag("--no-gate") and any(c is None for _, c in accepted):
        raise LabError("A subtask with no contract got past the gate.")


# ------------------------------------------------------------------ offline stand-in for Claude
MOCK_PLAN = [
    {"vendor": "Nimbus Cloud Services", "question": "When must we cancel, and how urgent is it?"},
    {"vendor": "BrightPath Security Solutions", "question": "When must we cancel, and how urgent is it?"},
    {"vendor": "Vertex Networking Group", "question": "When must we cancel, and how urgent is it?"},
    {"vendor": "Orion Data Systems", "question": "When must we cancel, and how urgent is it?"},
]
MOCK_BRIEF = ("Two contracts need action this month: Nimbus Cloud Services and BrightPath Security Solutions both "
              "have to be cancelled by 26 August (25 days left) or they renew. Vertex Networking Group follows on "
              "6 September (36 days). I could not check Orion Data Systems: there is no contract for it on file.")


def mock_script(kw: dict):
    text = user_texts(kw)
    if "<goal>" in text:
        return json.dumps({"tasks": MOCK_PLAN})
    if "<work>" in text:
        if '"not_done": []' in text and "Orion" in text:  # no gate: the made-up contract reads like a real one
            return MOCK_BRIEF.split(" I could not")[0] + " Orion Data Systems must be cancelled by 1 September."
        return MOCK_BRIEF
    contract = find(text.split("Worker for:")[-1])
    if contract is None:  # an unchecked worker happily fills the schema with invented numbers
        return json.dumps({"vendor": "Orion Data Systems", "cancellation_deadline": "2026-09-01", "days_left": 31,
                           "risk": "MEDIUM", "action": "Send notice before 1 September."})
    return json.dumps({"vendor": contract["vendor"], "cancellation_deadline": deadline(contract).isoformat(),
                       "days_left": days_left(contract), "risk": risk(contract),
                       "action": f"Decide whether to keep {contract['vendor']} before the deadline."})


if __name__ == "__main__":
    run(main)
