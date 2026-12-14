from anthropic import Anthropic

client = Anthropic()

file_obj = client.beta.files.upload(file=open("contracts.csv", "rb"))

response = client.beta.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=2048,
    betas=[
        "files-api-2025-04-14",
        "code-execution-2025-05-22",
        "context-management-2025-06-27",
    ],
    tools=[{"type": "code_execution_20250522", "name": "code_execution"}],
    context_management={
        "edits": [
            {
                "type": "clear_tool_uses_20250919",
                "trigger": {"type": "input_tokens", "value": 3000},
            }
        ]
    },
    messages=[{
        "role": "user",
        "content": [
            {"type": "container_upload", "file_id": file_obj.id},
            {"type": "text", "text": (
                "Using this CSV, write and run Python to calculate total "
                "annual_value for every contract where auto_renews is TRUE "
                "and notice_days requires cancellation before Sept 1, 2026 "
                "(assume today is August 1, 2026). Show your code and the result."
            )},
        ],
    }],
)
for block in response.content:
    if block.type == "text":
        print(block.text)