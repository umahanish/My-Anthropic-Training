"""Lab 7: guardrails for an agent that can act. Read tools run freely; a write tool waits for a person.

    Claude -> read tool (list_contracts, get_contract)  -> runs at once
           -> write tool (send_cancellation_notice)      -> policy check in code -> a PERSON approves?
                                                             yes -> run it     no -> is_error "declined, don't retry"
    every call -> audit log        step limit -> the loop always ends

Nothing is really sent: the write tool only adds a line to an in-memory outbox.

Run
    python lab7_human_approval.py --mock                 # asks you y/n for each notice
    python lab7_human_approval.py --mock --approve all   # approve everything (for a quick demo)
    python lab7_human_approval.py --mock --approve none  # decline everything: the agent must report it
    python lab7_human_approval.py
Try (live)
    python lab7_human_approval.py --goal "Cancel the Fixed-Term Consulting contract"   # the policy check blocks it
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone

from agentlab import SMART, LabError, ask, banner, make_client, option, run, text_of, tool_call, tool_results
from contracts_data import CONTRACTS, days_left, find, record, risk

GOAL = "Send a cancellation notice for every contract that is HIGH renewal risk, then tell me what was done."
SYSTEM = ("You manage vendor contracts. Use tools for every fact. send_cancellation_notice needs a person's "
          "approval; if a call is declined, do not retry it, and say so in your answer.")
WRITE_TOOLS = {"send_cancellation_notice"}
MAX_NOTICES = 3

TOOLS = [
    {"name": "list_contracts", "strict": True,
     "description": "Every contract with its cancellation deadline, days left and renewal risk (HIGH/MEDIUM/LOW).",
     "input_schema": {"type": "object", "properties": {}, "required": [], "additionalProperties": False}},
    {"name": "get_contract", "strict": True, "description": "One contract's full record, by vendor name.",
     "input_schema": {"type": "object", "properties": {"vendor": {"type": "string"}},
                      "required": ["vendor"], "additionalProperties": False}},
    {"name": "send_cancellation_notice", "strict": True,
     "description": "Send the vendor written notice that we will not renew. Irreversible. Needs human approval.",
     "input_schema": {"type": "object",
                      "properties": {"vendor": {"type": "string"}, "reason": {"type": "string"}},
                      "required": ["vendor", "reason"], "additionalProperties": False}},
]

OUTBOX: list[str] = []
AUDIT: list[dict] = []
APPROVALS: list[str] = []


def list_contracts() -> list[dict]:
    return [{"vendor": c["vendor"], "ref": c["ref"], "deadline": record(c)["cancellation_deadline"],
             "days_left": days_left(c) if c["auto_renews"] else None, "risk": risk(c)} for c in CONTRACTS]


def get_contract(vendor: str) -> dict:
    c = find(vendor)
    if c is None:
        raise KeyError(f"no contract for {vendor!r}")
    return record(c)


def send_cancellation_notice(vendor: str, reason: str) -> str:
    c = find(vendor)
    if c is None:
        raise KeyError(f"no contract for {vendor!r}")
    OUTBOX.append(f"To {c['vendor']}: notice of non-renewal for {c['ref']} ({reason})")
    return f"Notice for {c['ref']} placed in the outbox (simulation, nothing was emailed)."


REGISTRY = {"list_contracts": list_contracts, "get_contract": get_contract,
            "send_cancellation_notice": send_cancellation_notice}


# ------------------------------------------------------------------ guardrails
def policy_problem(name: str, args: dict) -> str | None:
    """Rules code enforces before a person is even asked."""
    if name not in WRITE_TOOLS:
        return None
    c = find(args.get("vendor", ""))
    if c is None:
        return "unknown vendor"
    if not c["auto_renews"]:
        return "this contract does not auto-renew, so no notice is needed"
    if days_left(c) < 0:
        return "the cancellation deadline has passed; a person must handle this"
    if len(OUTBOX) >= MAX_NOTICES:
        return f"limit of {MAX_NOTICES} notices per run reached"
    return None


def approved(name: str, args: dict, mode: str) -> bool:
    if mode in ("all", "none"):
        yes = mode == "all"
    else:
        yes = input(f"    APPROVE {name}({json.dumps(args)})? [y/N] ").strip().lower() in ("y", "yes")
    if yes:
        APPROVALS.append(args.get("vendor", ""))
    return yes


def execute(block, mode: str) -> dict:
    entry = {"time": datetime.now(timezone.utc).strftime("%H:%M:%S"), "tool": block.name, "input": block.input}
    problem = policy_problem(block.name, block.input)
    if problem:
        entry["outcome"] = f"blocked by policy: {problem}"
    elif block.name in WRITE_TOOLS and not approved(block.name, block.input, mode):
        entry["outcome"] = "declined by a person"
    else:
        try:
            content = json.dumps(REGISTRY[block.name](**block.input))
            entry["outcome"] = "ran"
            AUDIT.append(entry)
            print(f"         {block.name}: ran")
            return {"type": "tool_result", "tool_use_id": block.id, "content": content}
        except Exception as exc:  # tool failures go back to the model
            entry["outcome"] = f"error: {exc}"
    AUDIT.append(entry)
    print(f"         {block.name}: {entry['outcome']}")
    message = f"Not done: {entry['outcome']}. Do not retry this call; report it to the user."
    return {"type": "tool_result", "tool_use_id": block.id, "content": message, "is_error": True}


def agent(client, goal: str, mode: str, max_steps: int) -> str | None:
    messages = [{"role": "user", "content": goal}]
    for step in range(1, max_steps + 1):
        response = ask(client, model=SMART, system=SYSTEM, messages=messages, tools=TOOLS, label=f"step {step}")
        messages.append({"role": "assistant", "content": response.content})
        calls = [b for b in response.content if b.type == "tool_use"]
        if not calls:
            return text_of(response)
        for block in calls:
            print(f"step {step}  Claude -> {block.name}({json.dumps(block.input)})")
        messages.append({"role": "user", "content": [execute(b, mode) for b in calls]})
    print(f"STOPPED: reached the {max_steps}-step limit")
    return None


def main() -> None:
    banner("Lab 7: human approval and guardrails")
    mode = option("--approve", "ask" if sys.stdin.isatty() else "none")
    if mode not in ("ask", "all", "none"):
        raise LabError("--approve must be ask, all or none")
    goal = option("--goal", GOAL)
    client = make_client(mock_script)
    print(f"Goal: {goal}\nApproval mode: {mode}\n")
    answer = agent(client, goal, mode, int(option("--max-steps", "6")))
    print(f"\nAnswer:\n{answer}\n")
    print("Audit log:")
    for entry in AUDIT:
        print("  " + json.dumps(entry))
    print("Outbox:" + ("".join(f"\n  {line}" for line in OUTBOX) or " (empty)"))
    writes = [e for e in AUDIT if e["tool"] in WRITE_TOOLS]
    ran = [e for e in writes if e["outcome"] == "ran"]
    gated = len(ran) <= len(APPROVALS)
    print(f"\nCHECKPOINT notices sent {len(OUTBOX)} | write calls {len(writes)} | "
          f"every write passed the approval gate: {'yes' if gated else 'NO'}")
    if not gated:
        raise LabError("A write ran without approval.")


# ------------------------------------------------------------------ offline stand-in for Claude
def mock_script(kw: dict):
    results = tool_results(kw)
    if not results:
        return [{"type": "text", "text": "I'll list the contracts first."}, tool_call("list_contracts", {})]
    if len(results) == 1:
        high = [c for c in json.loads(results[0]["content"]) if c["risk"] == "HIGH"]
        return [{"type": "text", "text": f"{len(high)} contracts are HIGH risk. Sending notices."}] + [
            tool_call("send_cancellation_notice", {"vendor": c["vendor"], "reason": f"{c['days_left']} days left"})
            for c in high]
    sends = results[1:]
    done = sum(not r.get("is_error") for r in sends)
    if done == len(sends):
        return (f"Done: I sent cancellation notices for both HIGH-risk contracts, Nimbus Cloud Services and "
                f"BrightPath Security Solutions. Both had 25 days left before their 26 August deadline.")
    if done == 0:
        return ("I did not send any notices: both were declined, so I did not retry them. Nimbus Cloud Services and "
                "BrightPath Security Solutions will renew unless someone sends notice by 26 August.")
    return (f"I sent {done} of {len(sends)} notices. The rest were declined and I did not retry them; "
            "the audit log shows which. Any contract without a notice renews after its 26 August deadline.")


if __name__ == "__main__":
    run(main)
