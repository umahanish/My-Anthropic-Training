"""Capstone solution: IT incident triage, built from four patterns.

    ticket -> classify (routing, fast model, structured output)
           -> REQUEST          -> service-desk queue, no model call
           -> low confidence   -> a person triages it
           -> P1               -> impact + next steps in parallel (sectioning)
                                  -> status update with checks (evaluator-optimizer, at most 3 rounds)
                                  -> page on-call only with approval (human in the loop)
           -> everything else  -> one-line summary for the queue (fast model)

Run
    python triage_solution.py --mock
    python triage_solution.py --mock --approve all
    python triage_solution.py
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from triage_kit import CLASSIFY_SCHEMA, PRIORITY_GUIDE, run_capstone, update_problems

from agentlab import FAST, SMART, ask, json_of, run, text_of

CONFIDENCE_FLOOR = 0.7
MAX_ROUNDS = 3


def classify(client, ticket: dict) -> dict:
    prompt = f"Classify this IT ticket.\n{PRIORITY_GUIDE}\n<ticket id=\"{ticket['id']}\">{ticket['text']}</ticket>"
    return json_of(ask(client, model=FAST, schema=CLASSIFY_SCHEMA, label=f"classify {ticket['id']}",
                       messages=[{"role": "user", "content": prompt}]))


def section(client, ticket: dict, part: str) -> str:
    asks = {"impact": "In one sentence: who is affected and what is at risk?",
            "next_steps": "In one sentence: the first three things the on-call engineer should do."}
    prompt = f"Section: {part}\n{asks[part]}\n<ticket id=\"{ticket['id']}\">{ticket['text']}</ticket>"
    return text_of(ask(client, model=FAST, label=f"{part} {ticket['id']}", max_tokens=1500,
                       messages=[{"role": "user", "content": prompt}]))


def write_status_update(client, ticket: dict, impact: str) -> str:
    """Evaluator-optimizer: draft, check in code, feed problems back, stop after MAX_ROUNDS."""
    draft, problems = "", []
    for round_no in range(1, MAX_ROUNDS + 1):
        prompt = (f"Round {round_no}. Write a customer-facing status update for incident {ticket['id']}.\n"
                  f"<ticket>{ticket['text']}</ticket>\n<impact>{impact}</impact>")
        if problems:
            prompt += f"\n<previous>{draft}</previous>\n<fix>{' '.join(problems)}</fix>"
        draft = text_of(ask(client, model=SMART, label=f"update {ticket['id']} r{round_no}", max_tokens=1500,
                            messages=[{"role": "user", "content": prompt}]))
        problems = update_problems(ticket, draft)
        print(f"  {ticket['id']} status update round {round_no}: {'passes' if not problems else problems}")
        if not problems:
            break
    return draft


def route(client, ticket: dict, label: dict) -> dict:
    if label["category"] == "REQUEST":
        return {"handled_by": "service desk", "summary": "Queued as a planned request (no model call)."}
    if label["confidence"] < CONFIDENCE_FLOOR:
        return {"handled_by": "person", "summary": f"Low confidence ({label['confidence']:.2f}): needs human triage."}
    if label["priority"] == "P1":
        with ThreadPoolExecutor(max_workers=2) as pool:
            impact, steps = pool.map(lambda part: section(client, ticket, part), ["impact", "next_steps"])
        update = write_status_update(client, ticket, impact)
        return {"handled_by": "on-call", "summary": f"{impact} Next: {steps}", "status_update": update}
    summary = text_of(ask(client, model=FAST, label=f"summary {ticket['id']}", max_tokens=1500,
                          messages=[{"role": "user", "content": f"Summarize for the queue in one line.\n"
                                     f"<ticket id=\"{ticket['id']}\">{ticket['text']}</ticket>"}]))
    return {"handled_by": "queue", "summary": summary}


def page_on_call(ticket: dict, approve: str) -> bool:
    """Paging wakes a person up, so a human approves it. 'ask' prompts; 'all'/'none' are for demos."""
    if approve == "ask":
        return input(f"  Page on-call for {ticket['id']}? [y/N] ").strip().lower() in ("y", "yes")
    return approve == "all"


if __name__ == "__main__":
    import sys
    run(lambda: run_capstone(sys.modules[__name__]))
