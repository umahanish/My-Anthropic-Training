"""Capstone starter: fill in the four TODOs. The kit runs them for five tickets and checks your results.

Run it as you go:
    python triage_starter.py --mock      # offline; works once every TODO is done
    python check_capstone.py             # grades this file (use --solution to grade the reference)

Tools you can use (all imported below):
    ask(client, model=..., messages=[...], schema=..., label=..., max_tokens=1500)  -> response
    json_of(response) -> dict        text_of(response) -> str
    update_problems(ticket, draft)   -> list of problems with a status update ([] means it passes)
    FAST (cheap, quick model) and SMART (stronger model)

The mock understands prompts built the way the comments describe, so keep the phrases in quotes.
"""
from __future__ import annotations

from triage_kit import CLASSIFY_SCHEMA, PRIORITY_GUIDE, run_capstone, update_problems  # noqa: F401

from agentlab import FAST, SMART, ask, json_of, run, text_of  # noqa: F401

CONFIDENCE_FLOOR = 0.7
MAX_ROUNDS = 3


def classify(client, ticket: dict) -> dict:
    """ROUTING, step 1. Return {"category", "priority", "confidence"}.

    TODO: ask the FAST model with schema=CLASSIFY_SCHEMA. Start the prompt with "Classify this IT ticket.",
    add PRIORITY_GUIDE, and include ticket['id'] and ticket['text']. Return json_of(response).
    """
    raise NotImplementedError("TODO 1: classify")


def write_status_update(client, ticket: dict, impact: str) -> str:
    """EVALUATOR-OPTIMIZER. Return a status update that passes update_problems().

    TODO: loop round 1..MAX_ROUNDS. Each prompt starts "Round N." and names ticket['id'].
    Ask SMART for a draft, check it with update_problems(ticket, draft), and if there are problems put them
    (and the previous draft) in the next round's prompt. Stop as soon as it passes.
    """
    raise NotImplementedError("TODO 3: status update loop")


def route(client, ticket: dict, label: dict) -> dict:
    """ROUTING, step 2, plus SECTIONING for P1. Return {"handled_by", "summary"} and, for P1, "status_update".

    TODO, in this order:
      - category REQUEST            -> {"handled_by": "service desk", ...} with no model call
      - confidence < CONFIDENCE_FLOOR -> {"handled_by": "person", ...}
      - priority P1                 -> run two FAST calls AT THE SAME TIME (ThreadPoolExecutor), one whose
                                       prompt starts "Section: impact" and one "Section: next_steps";
                                       then status_update = write_status_update(client, ticket, impact);
                                       return {"handled_by": "on-call", "summary": ..., "status_update": ...}
      - anything else               -> one FAST call for a one-line summary; {"handled_by": "queue", ...}
    """
    raise NotImplementedError("TODO 2: route")


def page_on_call(ticket: dict, approve: str) -> bool:
    """HUMAN IN THE LOOP. Return True only if a person approved paging for this ticket.

    TODO: approve is "ask", "all" or "none". For "ask", use input() and accept only y/yes.
    """
    raise NotImplementedError("TODO 4: approval gate")


if __name__ == "__main__":
    import sys
    run(lambda: run_capstone(sys.modules[__name__]))
