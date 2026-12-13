"""Lab 1: the agent loop. Claude asks for tools; your code runs them and returns real results.

The pattern
    question -> Claude -> tool_use? -> your code runs the tool -> tool_result -> Claude -> ... -> answer
Claude never "knows" the contract or today's date. It has to ask, and the answer rests on
what the tools return (ground truth), not on a guess.

Run
    python lab1_agent_loop.py --mock                  # offline
    python lab1_agent_loop.py                         # live
Try
    python lab1_agent_loop.py --mock --max-steps 1    # the step cap stops a loop that runs too long
    python lab1_agent_loop.py --mock --break-tool     # a tool fails; Claude gets is_error and says so
    python lab1_agent_loop.py --mock --question "Which contract has the most days left before its deadline?"
"""
from __future__ import annotations

import json
from datetime import date

from agentlab import SMART, TODAY, LabError, ask, banner, flag, make_client, option, run, text_of, tool_call, tool_results
from contracts_data import CONTRACTS, deadline, days_left, find, record

QUESTION = "Is the Nimbus contract's cancellation deadline already in the past? How many days do we have?"
SYSTEM = "You help an IT team manage vendor contracts. Use the tools for every fact and date; never guess."

TOOLS = [
    {
        "name": "get_contract",
        "description": "Look up one vendor contract by vendor name. Returns its end date, notice period, "
                       "cancellation deadline, auto-renew flag and annual value.",
        "strict": True,
        "input_schema": {"type": "object", "properties": {"vendor": {"type": "string"}},
                         "required": ["vendor"], "additionalProperties": False},
    },
    {
        "name": "get_todays_date",
        "description": "Today's date in ISO format (YYYY-MM-DD).",
        "strict": True,
        "input_schema": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
    {
        "name": "days_between",
        "description": "Calendar days from start to end (negative if end is before start). Dates are YYYY-MM-DD.",
        "strict": True,
        "input_schema": {"type": "object", "properties": {"start": {"type": "string"}, "end": {"type": "string"}},
                         "required": ["start", "end"], "additionalProperties": False},
    },
]


# ------------------------------------------------------------------ the tools (plain Python)
def get_contract(vendor: str) -> dict:
    if flag("--break-tool"):
        raise ConnectionError("contract database timed out")
    c = find(vendor)
    if c is None:
        raise KeyError(f"no contract for {vendor!r}; known vendors: {', '.join(x['vendor'] for x in CONTRACTS)}")
    return record(c)


def get_todays_date() -> str:
    return TODAY  # fixed for the course scenario


def days_between(start: str, end: str) -> int:
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


REGISTRY = {"get_contract": get_contract, "get_todays_date": get_todays_date, "days_between": days_between}


def execute(block) -> dict:
    """Run one tool_use block. Failures go back to Claude as is_error, not as a crash."""
    try:
        result = REGISTRY[block.name](**block.input)
        print(f"         tool   -> {json.dumps(result)[:110]}")
        return {"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(result)}
    except Exception as exc:  # the model should hear about any tool failure
        print(f"         tool   -> ERROR {exc}")
        return {"type": "tool_result", "tool_use_id": block.id, "content": f"Error: {exc}", "is_error": True}


# ------------------------------------------------------------------ the loop
def agent(client, question: str, max_steps: int) -> str | None:
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        response = ask(client, model=SMART, system=SYSTEM, messages=messages, tools=TOOLS, label=f"step {step}")
        messages.append({"role": "assistant", "content": response.content})  # keep every block, thinking included
        calls = [b for b in response.content if b.type == "tool_use"]
        if not calls:
            print(f"step {step}  Claude -> final answer (stop_reason={response.stop_reason})")
            return text_of(response)
        results = []
        for block in calls:
            print(f"step {step}  Claude -> {block.name}({json.dumps(block.input)})")
            results.append(execute(block))
        messages.append({"role": "user", "content": results})  # all results in ONE user message
    print(f"STOPPED: reached the {max_steps}-step limit without a final answer")
    return None


def main() -> None:
    banner("Lab 1: the agent loop (tools give Claude ground truth)")
    question = option("--question", QUESTION)
    max_steps = int(option("--max-steps", "6"))
    client = make_client(mock_script)
    print(f"Question: {question}\n")
    answer = agent(client, question, max_steps)
    if answer is None:
        return
    print(f"\nAnswer:\n{answer}\n")
    if question == QUESTION and not flag("--break-tool"):
        nimbus = find("Nimbus")
        expected = f"{deadline(nimbus).isoformat()}, {days_left(nimbus)} days left"
        ok = str(days_left(nimbus)) in answer and ("08-26" in answer or "August 26" in answer)
        print(f"CHECKPOINT ground truth: deadline {expected} | answer matches: {'yes' if ok else 'NO'}")
        if not ok:
            raise LabError("The answer does not match the ground truth. Read the tool trace above.")


# ------------------------------------------------------------------ offline stand-in for Claude
def mock_script(kw: dict):
    """Plays Claude: first ask for data, then do the date maths with a tool, then answer."""
    results = tool_results(kw)
    if not results:
        return [{"type": "text", "text": "I'll look up the contract and today's date."},
                tool_call("get_contract", {"vendor": "Nimbus Cloud Services"}), tool_call("get_todays_date", {})]
    if any(r.get("is_error") for r in results):
        return ("I couldn't read the Nimbus contract: the contract tool returned an error, so I can't "
                "confirm the deadline. Please retry, or check the contract system.")
    contract = json.loads(results[0]["content"])
    today = json.loads(results[1]["content"])
    if len(results) == 2:
        return [tool_call("days_between", {"start": today, "end": contract["cancellation_deadline"]})]
    left = int(results[2]["content"])
    return (f"No, it is not in the past yet. The Nimbus cancellation deadline is {contract['cancellation_deadline']} "
            f"(end date {contract['end']} minus {contract['notice_days']} days' notice). Today is {today}, "
            f"so you have {left} days. The contract auto-renews, so act before then if you plan to cancel.")


if __name__ == "__main__":
    run(main)
