---
name: fix-bug
description: Fix a specific bug end to end, test first
argument-hint: [what is wrong]
disable-model-invocation: true
---

Fix this bug: $ARGUMENTS

1. Find the code that causes it. Say which file and function.
2. Write a failing test that reproduces it, unless one already exists. Run it and show it failing.
3. Make the smallest change that fixes it.
4. Run `python -m pytest -q` and show the output. Keep going until everything passes.
5. Commit with a message that says what was wrong and how you fixed it.
