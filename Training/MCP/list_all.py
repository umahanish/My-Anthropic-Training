"""Lab 4.2: discover everything a server offers, the way a host application does.

Run:  python list_all.py
"""
import asyncio

from fastmcp import Client

from contract_server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        print("Tools:     ", [t.name for t in await client.list_tools()])
        print("Prompts:   ", [p.name for p in await client.list_prompts()])
        print("Resources: ", [str(r.uri) for r in await client.list_resources()])
        # Resources with a {placeholder} are "resource templates", listed separately.
        templates = await client.list_resource_templates()
        print("Templates: ", [t.uri_template for t in templates])

        prompt = await client.get_prompt("renewal_review_prompt", {"vendor_name": "Nimbus Cloud Services"})
        print("Prompt text:", prompt.messages[0].content.text)


asyncio.run(main())
