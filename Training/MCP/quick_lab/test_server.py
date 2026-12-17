"""Test every tool of a lab server, in memory or by URL. The checks are the same; only the Client line changes.

    python test_server.py                                   # contract server, in memory: no server, no port
    python test_server.py --url http://127.0.0.1:8000/mcp   # by URL: start `python mcp_lab.py` first
    python test_server.py --lab travel                      # travel server, in memory
    python test_server.py --lab travel --url http://127.0.0.1:8000/mcp   # start `python travel_lab.py` first

Each line says PASS or FAIL, with what came back. Exit code 0 means everything passed.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys

from fastmcp import Client

failures = 0


def report(ok: bool, label: str, detail: str) -> None:
    global failures
    failures += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {label}: {detail}")


async def contract_checks(target) -> None:
    async with Client(target, timeout=20) as client:
        # 1. Discovery: what does the server offer, and what does each tool expect?
        tools = {t.name: t for t in await client.list_tools()}
        expected = {"list_contracts", "get_contract", "notice_deadline", "search_contracts"}
        report(expected <= set(tools), "tools/list", ", ".join(sorted(tools)))
        for name in sorted(expected & set(tools)):
            args = ", ".join(f"{k}: {v.get('type', 'any')}" for k, v in tools[name].input_schema.get("properties", {}).items())
            print(f"         {name}({args})")

        # 2. Lookup scenario
        r = await client.call_tool("get_contract", {"vendor_name": "Nimbus Cloud Services"})
        report(r.data.get("end_date") == "2026-09-25", "Lookup get_contract(Nimbus)", json.dumps(r.data))

        # 3. Calculation scenario: the tool computes, the model doesn't guess
        r = await client.call_tool("notice_deadline", {"vendor_name": "Vertex Networking Group"})
        report(r.data.get("deadline") == "2026-09-06" and r.data.get("days_left") == 36,
               "Calculation notice_deadline(Vertex)", json.dumps(r.data))

        # 4. RAG scenario: retrieval over the contract documents
        r = await client.call_tool("search_contracts", {"query": "who runs our WAN circuits", "top_k": 3})
        top = r.structured_content["result"][0] if r.structured_content and r.structured_content.get("result") else {}
        report(top.get("vendor") == "Vertex Networking Group", "RAG search_contracts(WAN circuits)",
               f"top hit {top.get('vendor')} from {top.get('source')}")

        # 5. Error scenario: a clear error the model can read, not a crash and not fake data
        r = await client.call_tool("get_contract", {"vendor_name": "Acme"}, raise_on_error=False)
        report(r.is_error, "Error get_contract(Acme)", r.content[0].text[:90] + "...")

        # 6. Resource
        contents = await client.read_resource("contract://brightpath-security-solutions")
        report('"BPS-2025-0087"' in contents[0].text, "Resource contract://brightpath-security-solutions", contents[0].text[:70] + "...")


async def travel_checks(target) -> None:
    async with Client(target, timeout=20) as client:
        tools = {t.name: t for t in await client.list_tools()}
        expected = {"list_flights", "flight_status", "destination_weather", "convert_currency"}
        report(expected <= set(tools), "tools/list", ", ".join(sorted(tools)))
        for name in sorted(expected & set(tools)):
            args = ", ".join(f"{k}: {v.get('type', 'any')}" for k, v in tools[name].input_schema.get("properties", {}).items())
            print(f"         {name}({args})")

        r = await client.call_tool("flight_status", {"flight_number": "FA101"})
        report(r.data.get("to") == "Paris" and r.data.get("status") == "On time", "Lookup flight_status(FA101)", json.dumps(r.data))

        r = await client.call_tool("destination_weather", {"city": "Paris"})
        report(r.data.get("temp_c") == 6 and r.data.get("local_currency") == "EUR", "Weather destination_weather(Paris)", json.dumps(r.data))

        r = await client.call_tool("convert_currency", {"amount": 500, "from_currency": "QAR", "to_currency": "EUR"})
        report(r.data.get("result") == 118.13, "Calculation convert_currency(500 QAR -> EUR)", json.dumps(r.data))

        r = await client.call_tool("flight_status", {"flight_number": "XX999"}, raise_on_error=False)
        report(r.is_error, "Error flight_status(XX999)", r.content[0].text[:90] + "...")

        # The chain an agent will do: flight -> where it lands -> weather there -> money in that currency
        flight = (await client.call_tool("flight_status", {"flight_number": "DW220"})).data
        weather = (await client.call_tool("destination_weather", {"city": flight["to"]})).data
        money = (await client.call_tool("convert_currency", {"amount": 500, "from_currency": "QAR",
                                                             "to_currency": weather["local_currency"]})).data
        report(money["to"] == "GBP", "Chain DW220 -> London weather -> QAR to GBP",
               f"{flight['status']} {flight['delay_minutes']} min, {weather['temp_c']} C {weather['conditions']}, "
               f"500 QAR = {money['result']} {money['to']}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", help="test a running server by URL instead of in memory")
    p.add_argument("--lab", choices=["contracts", "travel"], default="contracts")
    a = p.parse_args()
    if a.url:
        target, mode = a.url, f"by URL {a.url}"
    elif a.lab == "travel":
        from travel_lab import mcp  # the server object itself: Client(mcp) runs it in memory
        target, mode = mcp, "in memory"
    else:
        from mcp_lab import mcp
        target, mode = mcp, "in memory"
    print(f"Testing the {a.lab} lab server {mode}\n")
    checks = travel_checks if a.lab == "travel" else contract_checks
    try:
        asyncio.run(checks(target))
    except Exception as exc:  # connection problems: say what to do, not a stack trace
        print(f"[FAIL] Could not talk to the server: {type(exc).__name__}: {exc}")
        if a.url:
            print(f"       Fix: start it with `python {'travel_lab' if a.lab == 'travel' else 'mcp_lab'}.py` in another terminal, "
                  "and copy the MCP URL it prints.")
        sys.exit(1)
    print(f"\n{'All checks passed.' if not failures else f'{failures} check(s) failed.'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
