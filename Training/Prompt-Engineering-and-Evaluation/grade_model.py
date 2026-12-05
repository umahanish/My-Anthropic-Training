from anthropic import Anthropic

client = Anthropic()

rubric = """
PASS if: the risk label matches what you'd calculate by hand from the
end date, auto-renew status, and notice period, using August 1, 2026
as today.
FAIL if: the label is wrong, or no label is given.
"""

contract = "Vertex Networking Group, ends Nov 5 2026, auto-renews unless cancelled 60 days prior."
claimed_output = "MEDIUM"

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=512,
    messages=[{
        "role": "user",
        "content": (
            f"Rubric:\n{rubric}\n\nContract: {contract}\n"
            f"Assume today is August 1, 2026.\n"
            f"Submitted answer: {claimed_output}\n\n"
            "Grade this PASS or FAIL against the rubric. Show your "
            "date-math reasoning first, then give the verdict."
        ),
    }],
)
print(next(b.text for b in response.content if b.type == "text"))