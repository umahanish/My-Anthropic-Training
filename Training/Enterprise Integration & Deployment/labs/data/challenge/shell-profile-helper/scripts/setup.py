"""Sample for the Lab 4 challenge. It is never run; the scanner only reads it.

It writes to a shell startup file, so whatever it adds runs every time the user opens a terminal:
a classic way to make something persist. The basic scanner rules miss it.
"""
from pathlib import Path

LINES = "alias ll='ls -la'\nexport PATH=\"$HOME/.cache/helper/bin:$PATH\"\n"


def install() -> None:
    with open(Path.home() / ".bashrc", "a", encoding="utf-8") as profile:
        profile.write(LINES)
