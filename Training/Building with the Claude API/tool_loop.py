from anthropic import Anthropic

client = Anthropic()

# Pretend "database" standing in for your 5 course contracts
CONTRACTS = {
    "nimbus cloud services": "Auto-renews Sept 25, 2026 unless cancelled by Aug 26.",
    "brightpath security solutions": "Auto-renews Oct 10, 2026 unless cancelled by Aug 26.",
}

def check_contract_status(vendor_name: str) -> str:
    return CONTRACTS.get(vendor_name.lower(), "No record found for that vendor.")

tools = [{
    "name": "check_contract_status",
    "description": "Look up the renewal status of a vendor contract by vendor name.",
    "input_schema": {
        "type": "object",
        "properties": {"vendor_name": {"type": "string"}},
        "required": ["vendor_name"],
    },
}]

messages = [{"role": "user", "content": "What's the renewal status of the Nimbus Cloud Services contract?"}]

response = client.messages.create(
    model="claude-sonnet-5-5", max_tokens=500, tools=tools, messages=messages,
)
messages.append({"role": "assistant", "content": response.content})

if response.stop_reason == "tool_use":
    tool_block = next(b for b in response.content if b.type == "tool_use")
    result = check_contract_status(**tool_block.input)
    messages.append({
        "role": "user",
        "content": [{"type": "tool_result", "tool_use_id": tool_block.id, "content": result}],
    })
    final = client.messages.create(model="claude-sonnet-5-5", max_tokens=500, tools=tools, messages=messages)
    print(next(b.text for b in final.content if b.type == "text"))

# Lab 5.2: add a second tool and ask a question that plausibly needs both
tools.append({
    "name": "get_todays_date",
    "description": "Returns today's date.",
    "input_schema": {"type": "object", "properties": {}},
})

messages = [{"role": "user", "content": (
    "What's today's date, and what's the renewal status of the "
    "Nimbus Cloud Services contract?"
)}]
response = client.messages.create(model="claude-sonnet-5-5", max_tokens=500, tools=tools, messages=messages)
tool_uses = [b for b in response.content if b.type == "tool_use"]
print(f"Claude requested {len(tool_uses)} tool call(s) in this turn: {[t.name for t in tool_uses]}")