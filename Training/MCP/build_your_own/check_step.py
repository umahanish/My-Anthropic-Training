"""Check your Build Your Own MCP Server work, one step at a time.

    python check_step.py 1            # check step 1 of my_server.py
    python check_step.py all          # check steps 1 to 6
    python check_step.py 3 --file my_server_solution.py

Each check talks to your server the way a real MCP client does (in memory for steps 1-5,
over HTTP for step 6) and tells you what is missing and how to fix it.
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.util
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
NIMBUS = "Nimbus Cloud Services"


class StepFailed(Exception):
    def __init__(self, msg: str, *fixes: str):
        super().__init__(msg)
        self.fixes = fixes


def load_server(path: Path):
    if not path.exists():
        raise StepFailed(f"File not found: {path}")
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))  # so 'from contract_data import ...' works
    spec = importlib.util.spec_from_file_location("student_server", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except SyntaxError as e:
        raise StepFailed(f"Python can't read your file: {e.msg} (line {e.lineno}).",
                         "Check the line above it too: a missing ')' or ':' often shows up one line later.",
                         "When you uncomment code, remove only the '# ' and keep the spaces after it.")
    except Exception as e:
        raise StepFailed(f"Your file fails when it loads: {type(e).__name__}: {e}")
    if not hasattr(module, "mcp"):
        raise StepFailed("Your file has no variable named 'mcp'.", "Keep the line: mcp = FastMCP(\"My Contract Server\")")
    return module


async def tool_names(client) -> dict:
    return {t.name: t for t in await client.list_tools()}


async def need_tool(client, name: str, step: int):
    tools = await tool_names(client)
    if name not in tools:
        raise StepFailed(f"No tool named '{name}'. Tools found: {sorted(tools) or 'none'}.",
                         f"Uncomment the STEP {step} block and put @mcp.tool() on the line above 'def {name}'.")
    tool = tools[name]
    if not (tool.description or "").strip() or "____" in (tool.description or ""):
        raise StepFailed(f"Tool '{name}' has no description.",
                         "Write a one-line docstring under the def line. The model reads it to decide when "
                         "to call the tool.")
    return tool


def no_blanks(module, step: int) -> None:
    src = Path(module.__file__).read_text()
    marker = f"# STEP {step}:"
    start = src.find(marker)
    nxt = src.find("# STEP", start + len(marker))
    block = src[start: nxt if nxt != -1 else len(src)]
    if "____" in "\n".join(line for line in block.splitlines() if not line.lstrip().startswith("#")):
        raise StepFailed(f"STEP {step} still has a ____ blank in it.", "Replace every ____ with real code.")


async def step1(client, module) -> str:
    no_blanks(module, 1)
    await need_tool(client, "list_vendors", 1)
    result = await client.call_tool("list_vendors", {})
    names = [str(v).lower() for v in (result.data or [])]
    if "nimbus cloud services" not in names or "brightpath security solutions" not in names:
        raise StepFailed(f"list_vendors returned {result.data!r}.",
                         "Return the vendor names from CONTRACTS: [name.title() for name in CONTRACTS]")
    return f"list_vendors -> {result.data}"


async def step2(client, module) -> str:
    no_blanks(module, 2)
    tool = await need_tool(client, "check_contract_status", 2)
    schema = getattr(tool, "input_schema", None) or getattr(tool, "inputSchema", None) or {}
    props = schema.get("properties", {})
    if "vendor_name" not in props:
        raise StepFailed(f"check_contract_status takes {list(props) or 'no inputs'}, not vendor_name.",
                         "Use: def check_contract_status(vendor_name: str) -> dict:")
    if props["vendor_name"].get("type") != "string":
        raise StepFailed("vendor_name has no 'string' type in the schema.",
                         "Add the type hint: vendor_name: str. FastMCP builds the schema from it.")
    ok = await client.call_tool("check_contract_status", {"vendor_name": NIMBUS})
    if not isinstance(ok.data, dict) or ok.data.get("end_date") != "2026-09-25":
        raise StepFailed(f"For '{NIMBUS}' the tool returned {ok.data!r}.", "Return find_contract(vendor_name).")
    bad = await client.call_tool("check_contract_status", {"vendor_name": "Acme"}, raise_on_error=False)
    if not bad.is_error:
        raise StepFailed("For an unknown vendor ('Acme') the tool reported success.",
                         "Let find_contract() raise ToolError, so the client sees isError: true.")
    return f"check_contract_status -> {ok.data}; Acme -> isError (good)"


async def step3(client, module) -> str:
    no_blanks(module, 3)
    templates = [t.uri_template for t in await client.list_resource_templates()]
    if not any(t.startswith("contract://{") for t in templates):
        raise StepFailed(f"No resource template contract://{{...}}. Templates found: {templates or 'none'}.",
                         'Uncomment STEP 3 and use @mcp.resource("contract://{vendor_name}").')
    try:
        contents = await client.read_resource("contract://nimbus-cloud-services")
    except Exception as e:
        raise StepFailed(f"Reading contract://nimbus-cloud-services failed: {e}",
                         "The name inside {...} must match the function argument: {vendor_name} and vendor_name.")
    text = " ".join(getattr(c, "text", "") or "" for c in contents)
    if "2026-09-25" not in text:
        raise StepFailed(f"contract://nimbus-cloud-services returned {text[:120]!r}.", "Return find_contract(vendor_name).")
    return f"contract://nimbus-cloud-services -> {text}"


async def step4(client, module) -> str:
    no_blanks(module, 4)
    prompts = {p.name: p for p in await client.list_prompts()}
    if "renewal_review_prompt" not in prompts:
        raise StepFailed(f"No prompt named renewal_review_prompt. Prompts found: {sorted(prompts) or 'none'}.",
                         "Uncomment STEP 4; the decorator is @mcp.prompt().")
    args = [a.name for a in (prompts["renewal_review_prompt"].arguments or [])]
    if "vendor_name" not in args:
        raise StepFailed(f"The prompt takes {args or 'no arguments'}, not vendor_name.")
    got = await client.get_prompt("renewal_review_prompt", {"vendor_name": NIMBUS})
    text = got.messages[0].content.text if got.messages else ""
    if NIMBUS not in text:
        raise StepFailed(f"The prompt text doesn't mention the vendor: {text!r}.",
                         "Put {vendor_name} inside the f-string.")
    return f"renewal_review_prompt -> {text}"


def result_text(r):
    """A tool's answer as plain data: structured data if there is any, else the first text block."""
    if r.data is not None:
        return r.data
    return r.content[0].text if r.content else None


async def deadline_for(client, vendor: str):
    r = await client.call_tool("notice_deadline", {"vendor_name": vendor}, raise_on_error=False)
    return r.is_error, str(result_text(r)).strip('"')


async def check_hidden_contract(client, module) -> None:
    """Add a contract the student has never seen, so a hard-coded answer doesn't pass."""
    contracts = getattr(module, "CONTRACTS", None)
    if not isinstance(contracts, dict):
        return
    contracts["checker test vendor"] = {"end_date": "2027-01-31", "auto_renews": False,
                                        "notice_days": 10, "annual_value": 1}
    try:
        _, got = await deadline_for(client, "Checker Test Vendor")
    finally:
        contracts.pop("checker test vendor", None)
    if got != "2027-01-21":
        raise StepFailed(f"For a contract ending 2027-01-31 with 10 days' notice you returned {got!r}; "
                         "expected '2027-01-21'.", "Compute the date from the contract; don't hard-code it.")


async def step5(client, module) -> str:
    await need_tool(client, "notice_deadline", 5)
    for vendor in (NIMBUS, "Brightpath Security Solutions"):
        is_error, got = await deadline_for(client, vendor)
        if is_error or got != "2026-08-26":
            raise StepFailed(f"notice_deadline('{vendor}') returned {got!r}; expected '2026-08-26'.",
                             "deadline = date.fromisoformat(c['end_date']) - timedelta(days=c['notice_days']); "
                             "return deadline.isoformat()")
    await check_hidden_contract(client, module)
    if not (await deadline_for(client, "Acme"))[0]:
        raise StepFailed("notice_deadline('Acme') reported success.", "Use find_contract(), which raises ToolError.")
    return "notice_deadline -> 2026-08-26 (and it computes, not hard-codes)"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def step6(path: Path) -> str:
    port = free_port()
    url = f"http://127.0.0.1:{port}/mcp"
    server = subprocess.Popen([sys.executable, str(path), "--http", "--port", str(port)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.time() + 20
        while time.time() < deadline:
            if server.poll() is not None:
                raise StepFailed("Your server stopped as soon as it started:\n" + (server.stderr.read() or "")[-600:])
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                time.sleep(0.3)
        else:
            raise StepFailed(f"Nothing listened on port {port} after 20 seconds.",
                             "Keep the STEP 6 block at the end of your file as it was given.")
        check = subprocess.run([sys.executable, str(HERE.parent / "check_mcp_url.py"), url,
                                "--tool", "check_contract_status", "--arg", f"vendor_name={NIMBUS}"],
                               capture_output=True, text=True, timeout=90)
        print("\n".join("        " + line for line in check.stdout.strip().splitlines()))
        if check.returncode != 0:
            raise StepFailed("The URL checker found a problem (see its FAIL line above).")
        return f"Your server works by URL ({url}). Next: connect it to Claude (README, step 7)."
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()


STEPS = {1: ("Your first tool", step1), 2: ("A tool with an input and an error", step2),
         3: ("A resource", step3), 4: ("A prompt", step4), 5: ("Your own tool with logic", step5),
         6: ("Test your server by URL", None)}


def report(step: int, ok: bool, msg: str, fixes: tuple) -> None:
    print(f"[{'PASS' if ok else 'FAIL'}] Step {step} ({STEPS[step][0]}): {msg}")
    for f in fixes:
        print(f"       Fix: {f}")


async def run_in_memory(path: Path, steps: list[int]) -> list[tuple[int, bool, str, tuple]]:
    import logging

    from fastmcp import Client

    # The checker calls tools with bad input on purpose; hide the server's own error log for those.
    logging.getLogger("fastmcp").setLevel(logging.CRITICAL)

    out = []
    try:
        module = load_server(path)
    except StepFailed as e:
        return [(s, False, str(e), e.fixes) for s in steps]
    async with Client(module.mcp) as client:
        for s in steps:
            try:
                out.append((s, True, await STEPS[s][1](client, module), ()))
            except StepFailed as e:
                out.append((s, False, str(e), e.fixes))
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", help="1-6, or 'all'")
    p.add_argument("--file", default=str(HERE / "my_server.py"), help="server file (default: my_server.py)")
    a = p.parse_args()
    steps = list(STEPS) if a.step == "all" else [int(a.step)]
    if any(s not in STEPS for s in steps):
        sys.exit("Step must be 1 to 6, or 'all'.")
    path = Path(a.file).resolve()

    results = asyncio.run(run_in_memory(path, [s for s in steps if s != 6]))
    for r in results:
        report(*r)
    failed = not all(ok for _, ok, _, _ in results)
    if 6 in steps and failed:
        print("[SKIP] Step 6: fix the steps above first.")
    elif 6 in steps:
        print("Step 6: starting your server over HTTP and running the URL checker...")
        try:
            report(6, True, step6(path), ())
        except StepFailed as e:
            report(6, False, str(e), e.fixes)
            failed = True
    if not failed:
        next_step = "" if a.step == "all" or steps[-1] >= 6 else f" On to step {steps[-1] + 1}!"
        print("\nAll checked steps pass." + next_step)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
