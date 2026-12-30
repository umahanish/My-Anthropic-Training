"""Architecture lab: three agent patterns and their failure handling, on real MCP servers reached by URL.

With --mock, missing local servers are started automatically and stopped when the lab exits.
For live runs, start the servers first, each in its own terminal:

    cd ../../MCP/quick_lab
    python mcp_lab.py      --no-browser               # contracts: http://127.0.0.1:8000/mcp
    python travel_lab.py   --no-browser --port 8001   # travel:    http://127.0.0.1:8001/mcp

Then, from this folder:

    python architecture_lab.py --part 1 --mock     # single agent with tools: it decides RAG search or calculation
    python architecture_lab.py --part 2 --mock     # planner and workers: plan, run workers in parallel, combine
    python architecture_lab.py --part 3 --mock     # orchestrator hands off to specialists (two MCP servers)
    python architecture_lab.py --part 4 --mock     # failure handling: retries, human approval, a rogue agent
    python check_lab.py                            # every part, checked (offline, starts the servers itself)

Drop --mock for live runs (needs `pip install anthropic` and ANTHROPIC_API_KEY, as in last week's labs).
Every part ends with a CHECKPOINT line that compares the answer with ground truth from the tools.
"""
from __future__ import annotations

import asyncio
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUICK_LAB = HERE.parents[1] / "MCP" / "quick_lab"
sys.path.insert(0, str(HERE.parent / "labs"))  # reuse the module's helpers: mock Claude, ask(), cost ledger

from fastmcp import Client  # noqa: E402

from agentlab import FAST, SMART, FakeClaude, LabError, ask, banner, flag, make_client, option, run, text_of, tool_call, tool_results  # noqa: E402

CONTRACTS_URL = option("--contracts-url", "http://127.0.0.1:8000/mcp")
TRAVEL_URL = option("--travel-url", "http://127.0.0.1:8001/mcp")
MAX_STEPS = int(option("--max-steps", "6"))
MAX_TOOL_CALLS = int(option("--max-tool-calls", "8"))


# ------------------------------------------------------------------ MCP tools, with retries
class McpTools:
    """An open MCP connection, shown to Claude as tools. Transient failures are retried with backoff."""

    def __init__(self, client: Client, flaky: bool = False):
        self.client, self.flaky, self.failed_once, self.claude_tools = client, flaky, set(), []

    async def load(self) -> McpTools:
        tools = await self.client.list_tools()
        self.claude_tools = [{"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
                             for t in tools]
        return self

    async def _call_once(self, name: str, args: dict):
        if self.flaky and name not in self.failed_once:  # --flaky: every tool's first call times out
            self.failed_once.add(name)
            raise TimeoutError(f"{name} timed out (simulated)")
        return await self.client.call_tool(name, args, raise_on_error=False)

    async def call(self, name: str, args: dict, attempts: int = 3) -> tuple[str, bool]:
        for attempt in range(1, attempts + 1):
            try:
                result = await self._call_once(name, args)
                return "\n".join(getattr(c, "text", "") for c in result.content), result.is_error
            except (TimeoutError, ConnectionError) as exc:  # transient: retry. A ToolError is not retried.
                print(f"         retry {attempt}/{attempts - 1}: {exc}" if attempt < attempts else f"         gave up: {exc}")
                if attempt == attempts:
                    return f"Error: {exc} after {attempts} attempts", True
                await asyncio.sleep(0.2 * 2 ** (attempt - 1))
        return "Error: unreachable", True


# ------------------------------------------------------------------ one agent loop, used by every pattern
async def agent_loop(claude, tools: McpTools, system: str, question: str, label: str,
                     local_tools: dict | None = None, model: str = SMART) -> tuple[str | None, list[str]]:
    """Claude asks for tools, we run them, until it answers or a limit stops it. Returns (answer, tools used)."""
    local_tools = local_tools or {}
    all_tools = tools.claude_tools + [spec for spec, _ in local_tools.values()]
    messages, used, calls_made = [{"role": "user", "content": question}], [], 0
    for step in range(1, MAX_STEPS + 1):
        response = await asyncio.to_thread(ask, claude, model=model, system=system, messages=messages,
                                           tools=all_tools, label=f"{label} step {step}")
        messages.append({"role": "assistant", "content": response.content})
        calls = [b for b in response.content if b.type == "tool_use"]
        if not calls:
            return text_of(response), used
        results = []
        for block in calls:
            calls_made += 1
            if calls_made > MAX_TOOL_CALLS:  # a budget on actions, not only on turns
                print(f"  [{label}] STOPPED: more than {MAX_TOOL_CALLS} tool calls. The agent is looping.")
                return None, used
            used.append(block.name)
            if block.name in local_tools:
                text, is_error = local_tools[block.name][1](**block.input)
            else:
                text, is_error = await tools.call(block.name, block.input)
            print(f"  [{label}] {block.name}({json.dumps(block.input)}) -> {'ERROR ' if is_error else ''}{text[:80]}")
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": text, "is_error": is_error})
        messages.append({"role": "user", "content": results})
    print(f"  [{label}] STOPPED: reached the {MAX_STEPS}-step limit without an answer.")
    return None, used


def checkpoint(ok: bool, what: str) -> None:
    print(f"\nCHECKPOINT {what}: {'yes' if ok else 'NO'}")
    if not ok:
        raise LabError("The result does not match the ground truth. Read the trace above.")


def _server_is_available(mcp_url: str) -> bool:
    scenarios_url = mcp_url.rsplit("/", 1)[0] + "/scenarios"
    try:
        with urllib.request.urlopen(scenarios_url, timeout=1) as response:
            return response.status == 200
    except (OSError, urllib.error.HTTPError):
        return False


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _start_server(script: str, servers: list[subprocess.Popen]) -> str:
    port = _free_port()
    process = subprocess.Popen(
        [sys.executable, str(QUICK_LAB / script), "--port", str(port), "--no-browser"],
        cwd=QUICK_LAB,
    )
    servers.append(process)
    mcp_url = f"http://127.0.0.1:{port}/mcp"
    scenarios_url = f"http://127.0.0.1:{port}/scenarios"
    for _ in range(60):
        if process.poll() is not None:
            raise LabError(f"{script} exited before becoming ready. Check its output and the FastMCP installation.")
        try:
            with urllib.request.urlopen(scenarios_url, timeout=1) as response:
                if response.status == 200:
                    return mcp_url
        except (OSError, urllib.error.HTTPError):
            time.sleep(0.25)
    raise LabError(f"{script} did not become ready at {mcp_url}.")


def _prepare_mock_servers(part: str, servers: list[subprocess.Popen]) -> None:
    global CONTRACTS_URL, TRAVEL_URL
    if not flag("--mock"):
        return
    if "--contracts-url" not in sys.argv and not _server_is_available(CONTRACTS_URL):
        CONTRACTS_URL = _start_server("mcp_lab.py", servers)
        print(f"Started contracts MCP server at {CONTRACTS_URL}")
    if part == "3" and "--travel-url" not in sys.argv and not _server_is_available(TRAVEL_URL):
        TRAVEL_URL = _start_server("travel_lab.py", servers)
        print(f"Started travel MCP server at {TRAVEL_URL}")


def _stop_servers(servers: list[subprocess.Popen]) -> None:
    for process in reversed(servers):
        if process.poll() is None:
            process.terminate()
    for process in reversed(servers):
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


# ------------------------------------------------------------------ Part 1: single agent with tools
SYS_SINGLE = ("[single] You answer questions about vendor contracts. Use search_contracts for what a contract says "
              "or which vendor does what; use notice_deadline for deadlines and days left. Never guess.")
PART1 = [("Which vendor provides endpoint security and vulnerability scanning?", "search_contracts", "BrightPath"),
         ("How many days are left to give notice on the BrightPath contract?", "notice_deadline", "25")]


async def part1(claude) -> None:
    banner("Part 1: single agent with tools (it chooses RAG search or calculation)")
    async with Client(CONTRACTS_URL, timeout=20) as c:
        tools = await McpTools(c).load()
        ok_all = True
        for question, want_tool, want_fact in PART1:
            print(f"\nQ: {question}")
            answer, used = await agent_loop(claude, tools, SYS_SINGLE, question, "agent")
            print(f"A: {answer}")
            ok_all &= bool(answer) and want_tool in used and want_fact in answer
            print(f"   chose {used}; expected {want_tool}")
    checkpoint(ok_all, "each question used the right tool and matches the data")


# ------------------------------------------------------------------ Part 2: planner and workers
SYS_PLANNER = ("[planner] Split the user's request into one task per vendor. Call list_contracts once, then reply "
               "with only a JSON list of vendor names that the request is about (all vendors if it says all).")
SYS_WORKER = ("[worker] You check ONE vendor. Call notice_deadline and search_contracts for that vendor, then reply "
              "with one line: vendor | deadline | days left | risk | what they provide.")
SYS_SYNTH = "[synth] Combine the worker lines into a short table, HIGH risk first. Use only the lines given."
PART2_Q = "For all our auto-renewing contracts, what is each deadline, the risk, and what does each vendor provide?"


async def part2(claude) -> None:
    banner("Part 2: planner and workers (plan, fan out in parallel, combine)")
    async with Client(CONTRACTS_URL, timeout=20) as c:
        tools = await McpTools(c).load()
        plan_text, _ = await agent_loop(claude, tools, SYS_PLANNER, PART2_Q, "planner", model=FAST)
        try:
            vendors = json.loads(plan_text[plan_text.index("["): plan_text.rindex("]") + 1])
        except (TypeError, ValueError) as exc:
            raise LabError(f"The planner did not return a JSON list: {plan_text!r}") from exc
        print(f"\nPlan: {len(vendors)} workers -> {vendors}\n")
        started = time.perf_counter()
        lines = await asyncio.gather(*(agent_loop(claude, tools, SYS_WORKER, f"Vendor: {v}", f"worker {i + 1}", model=FAST)
                                       for i, v in enumerate(vendors)))
        print(f"\n{len(vendors)} workers finished in {time.perf_counter() - started:.1f}s (in parallel)")
        worker_lines = [line for line, _ in lines if line]
        resp = ask(claude, model=SMART, system=SYS_SYNTH, messages=[{"role": "user", "content": "\n".join(worker_lines)}],
                   label="synthesizer")
        print(f"\n{text_of(resp)}")
        truth = {}
        for v in vendors:
            text, _ = await tools.call("notice_deadline", {"vendor_name": v})
            truth[v] = json.loads(text)
    renewing = [v for v, d in truth.items() if d["deadline"]]
    ok = len(renewing) == 4 and all(truth[v]["deadline"] in "\n".join(worker_lines) for v in renewing)
    checkpoint(ok, "the plan covered the 4 auto-renewing contracts and every deadline matches the tool")


# ------------------------------------------------------------------ Part 3: orchestrator hands off to specialists
SYS_ROUTER = ("[router] Pick the specialist for the request. Reply with exactly one word: contracts (vendor contracts, "
              "renewals, suppliers) or travel (flights, weather, currency).")
SYS_CONTRACTS = "[contracts] You are the contracts specialist. Use your tools for every fact."
SYS_TRAVEL = "[travel] You are the travel specialist. Chain your tools: flight -> destination weather -> currency."
PART3 = [("Is flight DW220 on time, and how much is 300 QAR in the local currency where it lands?", "travel", "GBP"),
         ("When must we give notice to Alderwood Office Supplies?", "contracts", "2026-10-16")]


async def part3(claude) -> None:
    banner("Part 3: orchestrator hands off to specialists (each has its own MCP server)")
    async with Client(CONTRACTS_URL, timeout=20) as cc, Client(TRAVEL_URL, timeout=20) as tc:
        specialists = {"contracts": (await McpTools(cc).load(), SYS_CONTRACTS),
                       "travel": (await McpTools(tc).load(), SYS_TRAVEL)}
        ok_all = True
        for question, want, fact in PART3:
            route = text_of(ask(claude, model=FAST, system=SYS_ROUTER, messages=[{"role": "user", "content": question}],
                                label="router")).strip().lower().strip(".")
            print(f"\nQ: {question}\n   router -> {route}")
            if route not in specialists:
                raise LabError(f"The router answered {route!r}; it must be 'contracts' or 'travel'.")
            tools, system = specialists[route]
            answer, _ = await agent_loop(claude, tools, system, question, route)
            print(f"A: {answer}")
            ok_all &= route == want and bool(answer) and fact in answer
    checkpoint(ok_all, "each request reached the right specialist and the answer matches its tools")


# ------------------------------------------------------------------ Part 4: failure handling
SYS_GUARDED = ("[guarded] You manage vendor contracts. Use tools for every fact. send_cancellation_notice is "
               "irreversible and needs a person's approval; if it is declined, do not retry, and say so.")
NOTICE_SPEC = {"name": "send_cancellation_notice",
               "description": "Send a vendor written notice that we will not renew. Irreversible. Needs human approval.",
               "input_schema": {"type": "object", "properties": {"vendor_name": {"type": "string"}},
                                "required": ["vendor_name"], "additionalProperties": False}}
SENT: list[str] = []


def send_notice(vendor_name: str) -> tuple[str, bool]:
    """The write tool. Nothing is really sent. A person decides first (--approve yes|no, or asked at the keyboard)."""
    decision = option("--approve", "")
    if not decision:
        decision = input(f"\n  APPROVAL NEEDED: send a cancellation notice to {vendor_name}? [y/N] ").strip().lower()
    if decision not in ("y", "yes"):
        print(f"  [approval] declined: {vendor_name}")
        return "Declined by a person. Do not retry; report it.", True
    SENT.append(vendor_name)
    print(f"  [approval] approved: notice to {vendor_name} added to the outbox (nothing really sent)")
    return f"Notice to {vendor_name} queued.", False


async def part4(claude) -> None:
    banner("Part 4: failure handling (retries, human approval, a rogue agent)")
    async with Client(CONTRACTS_URL, timeout=20) as c:
        tools = await McpTools(c, flaky=flag("--flaky") or not flag("--rogue")).load()
        if flag("--rogue"):
            print("A rogue agent that keeps calling tools. The tool-call budget must stop it.\n")
            if not isinstance(claude, FakeClaude):  # a real model won't misbehave on demand, so the rogue is scripted
                print("(The rogue is always simulated, even without --mock: no API calls for this run.)\n")
                claude = FakeClaude(mock_script, 0)
            answer, used = await agent_loop(claude, tools, "[rogue] " + SYS_GUARDED, "Check Nimbus.", "rogue")
            checkpoint(answer is None and len(used) == MAX_TOOL_CALLS, f"the budget stopped the agent after {MAX_TOOL_CALLS} calls")
            return
        print("Every tool fails once (timeout), so you see the retries. Then the agent asks to send a notice.\n")
        goal = "Nimbus is HIGH risk. Confirm its deadline, then send the cancellation notice."
        answer, used = await agent_loop(claude, tools, SYS_GUARDED, goal, "agent",
                                        local_tools={"send_cancellation_notice": (NOTICE_SPEC, send_notice)})
        print(f"\nA: {answer}\nOutbox: {SENT or 'empty'}")
    approved = option("--approve", "") in ("y", "yes")
    ok = bool(answer) and "notice_deadline" in used and (SENT == ["Nimbus Cloud Services"] if approved else not SENT)
    checkpoint(ok, "retries recovered, and the notice went out only with a person's approval")


# ------------------------------------------------------------------ offline stand-in for Claude (--mock)
def mock_script(kw: dict):
    system, results = kw.get("system", ""), tool_results(kw)
    user = kw["messages"][0]["content"] if isinstance(kw["messages"][0]["content"], str) else ""
    last = [json.loads(r["content"]) if r["content"].startswith(("{", "[")) else r["content"] for r in results]
    if system.startswith("[single]"):
        if "endpoint security" in user:
            return [tool_call("search_contracts", {"query": "endpoint security vulnerability scanning"})] if not results \
                else f"{last[0][0]['vendor']} provides it ({last[0][0]['source']})."
        return [tool_call("notice_deadline", {"vendor_name": "BrightPath"})] if not results \
            else f"{last[0]['days_left']} days: the BrightPath notice deadline is {last[0]['deadline']}."
    if system.startswith("[planner]"):
        if not results:
            return [tool_call("list_contracts", {})]
        return json.dumps([c["vendor"] for c in last[0] if not c["vendor"].startswith("Fixed-Term")])
    if system.startswith("[worker]"):
        vendor = user.removeprefix("Vendor: ")
        if not results:
            return [tool_call("notice_deadline", {"vendor_name": vendor}),
                    tool_call("search_contracts", {"query": f"{vendor} service description"})]
        d, hits = last[0], last[1]
        provides = next((h["text"].split("Service Description: ", 1)[1] for h in hits
                         if h["vendor"] == vendor and "Service Description: " in h["text"]), "see contract")
        return f"{vendor} | {d['deadline']} | {d['days_left']} | {d['risk']} | {provides}"
    if system.startswith("[synth]"):
        rows = sorted(kw["messages"][0]["content"].splitlines(), key=lambda r: ("HIGH" not in r, "MEDIUM" not in r))
        return "Vendor | Deadline | Days left | Risk | Provides\n" + "\n".join(rows)
    if system.startswith("[router]"):
        return "travel" if any(w in user.lower() for w in ("flight", "weather", "qar")) else "contracts"
    if system.startswith("[travel]"):
        steps = [("flight_status", lambda: {"flight_number": "DW220"}),
                 ("destination_weather", lambda: {"city": last[0]["to"]}),
                 ("convert_currency", lambda: {"amount": 300, "from_currency": "QAR", "to_currency": last[1]["local_currency"]})]
        if len(results) < 3:
            name, args = steps[len(results)]
            return [tool_call(name, args())]
        f, w, m = last
        return f"{f['flight']} is {f['status'].lower()} by {f['delay_minutes']} minutes, landing in {f['to']} ({w['temp_c']} C). 300 QAR is {m['result']} {m['to']}."
    if system.startswith("[contracts]"):
        return [tool_call("notice_deadline", {"vendor_name": "Alderwood Office Supplies"})] if not results \
            else f"Give Alderwood notice by {last[0]['deadline']} ({last[0]['days_left']} days left)."
    if system.startswith("[rogue]"):
        # Never stops on its own, and asks for two tools per turn, so the action budget trips
        # before the turn limit does: a turn limit alone would let it make 12 calls.
        return [tool_call("get_contract", {"vendor_name": "Nimbus"}), tool_call("notice_deadline", {"vendor_name": "Nimbus"})]
    if system.startswith("[guarded]"):
        if not results:
            return [tool_call("notice_deadline", {"vendor_name": "Nimbus Cloud Services"})]
        if len(results) == 1:
            return [tool_call("send_cancellation_notice", {"vendor_name": "Nimbus Cloud Services"})]
        if results[-1].get("is_error"):
            return f"Nimbus's deadline is {last[0]['deadline']}. The cancellation notice was declined by a person, so I did not send it."
        return f"Nimbus's deadline is {last[0]['deadline']}. The cancellation notice is queued after approval."
    return "mock: no script for this system prompt"


def main() -> None:
    part = option("--part", "1")
    parts = {"1": part1, "2": part2, "3": part3, "4": part4}
    if part not in parts:
        raise LabError("--part must be 1, 2, 3 or 4")
    servers: list[subprocess.Popen] = []
    try:
        _prepare_mock_servers(part, servers)
        claude = make_client(mock_script, latency=0.05)
        asyncio.run(parts[part](claude))
    except RuntimeError as exc:
        if "connect" in str(exc).lower():
            raise LabError(f"{exc}. Start the quick-lab servers first (see the top of this file).") from exc
        raise
    finally:
        _stop_servers(servers)


if __name__ == "__main__":
    run(main)
