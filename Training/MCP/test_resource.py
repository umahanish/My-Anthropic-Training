"""Lab 3.2: read a resource in code, and see why URIs must not contain raw spaces.

Run:  python test_resource.py
"""
import asyncio
from urllib.parse import quote

from fastmcp import Client

from contract_server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        # 1. Raw space: the Python client refuses to send an invalid URI.
        try:
            await client.read_resource("contract://Nimbus Cloud Services")
        except ValueError as e:
            print("Raw space    ->", e)

        # 2. Fix A: percent-encode the value.
        encoded = quote("Nimbus Cloud Services")  # -> "Nimbus%20Cloud%20Services"
        result = await client.read_resource(f"contract://{encoded}")
        print("Encoded      ->", result[0].text)

        # 3. Fix B (better design): give resources URL-safe slugs.
        result = await client.read_resource("contract://nimbus-cloud-services")
        print("Slug         ->", result[0].text)


asyncio.run(main())
