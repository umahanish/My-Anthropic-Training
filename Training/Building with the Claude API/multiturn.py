import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import dotenv_values

api_key = os.getenv("ANTHROPIC_API_KEY") or dotenv_values(
    Path(__file__).resolve().parents[2] / ".env"
).get("ANTHROPIC_API_KEY")
if not api_key:
    raise RuntimeError(
        "ANTHROPIC_API_KEY is missing. Set it in the environment or the repository .env file."
    )

client = Anthropic(api_key=api_key)
messages = []


def ask(user_text):
    messages.append({"role": "user", "content": user_text})
    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=300,
        messages=messages,
    )

    text_blocks = [b.text for b in response.content if getattr(b, "type", None) == "text"]

    if not text_blocks:
        block_types = [getattr(b, "type", None) for b in response.content]
        raise RuntimeError(
            "Anthropic returned no text "
            f"(stop_reason={response.stop_reason!r}, content_types={block_types})."
        )

    reply = "".join(text_blocks)
    messages.append({"role": "assistant", "content": reply})
    print(f"Claude: {reply}\n")

ask("My name is Priya and I work on the Nimbus migration project. Remember that.")
ask("What's my name and what project am I working on?")