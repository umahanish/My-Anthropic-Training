"""Lab 7.2: borrow the client's model with the MRTR guard pattern (replaces ctx.sample()).

The server's ask_client_llm_for_risk tool returns InputRequiredResult in round 1.
This client answers it with sampling_handler, and FastMCP retries the call for you.

Run:  python sampling_client.py            # offline: a stand-in "model" answers
      python sampling_client.py --claude   # real answer from Claude (needs ANTHROPIC_API_KEY)
"""
import asyncio
import os
import sys

from fastmcp import Client

from contract_server import mcp

USE_CLAUDE = "--claude" in sys.argv


async def sampling_handler(messages, params, context) -> str:
    question = messages[-1].content.text
    print("  [client] server asked my model:", question)
    if not USE_CLAUDE:
        return "Offline stand-in: notice window is short and the contract auto-renews, so act now."
    import anthropic  # pip install anthropic

    reply = await anthropic.AsyncAnthropic().messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"),
        max_tokens=params.max_tokens or 200,
        system=params.system_prompt or "",
        messages=[{"role": "user", "content": question}],
    )
    return reply.content[0].text


async def log_handler(message) -> None:
    print("  [server log]", message.data.get("msg") if isinstance(message.data, dict) else message.data)


async def main() -> None:
    async with Client(mcp, sampling_handler=sampling_handler, log_handler=log_handler) as client:
        result = await client.call_tool("ask_client_llm_for_risk", {"vendor_name": "Nimbus Cloud Services"})
        print("Final answer:", result.data)


asyncio.run(main())
