"""Demo data and a lookup helper for the Build Your Own lab. You don't need to edit this file."""

from fastmcp.exceptions import ToolError

# Demo data: two vendor contracts. Keys are lower-case vendor names.
CONTRACTS = {
    "nimbus cloud services": {
        "end_date": "2026-09-25",
        "auto_renews": True,
        "notice_days": 30,
        "annual_value": 63000,
    },
    "brightpath security solutions": {
        "end_date": "2026-10-10",
        "auto_renews": True,
        "notice_days": 45,
        "annual_value": 24000,
    },
}


def find_contract(vendor_name: str) -> dict:
    """Find a contract by name or slug ('Nimbus Cloud Services' or 'nimbus-cloud-services')."""
    key = vendor_name.replace("-", " ").strip().lower()
    if key not in CONTRACTS:
        known = ", ".join(name.title() for name in CONTRACTS)
        # ToolError reaches the client as isError: true. The model reads this message.
        raise ToolError(f"No contract found for {vendor_name!r}. Known vendors: {known}.")
    return CONTRACTS[key]
