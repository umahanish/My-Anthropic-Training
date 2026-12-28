# Coding agent rules for this repository

You fix small bugs and add small features in this repository, then open a pull request
that a person reviews and merges. You never merge your own work.

## Project

- Python 3.10 or later. One module, `baggage_fees.py`; tests in `tests/`.
- Test command: `python -m pytest -q`

## Bug reports

1. If the report doesn't say what happened and what should have happened, ask for that before you change anything.
2. Find the cause by searching and reading the code. Say which file and function.
3. Write a test that fails because of the bug, run it and show it failing.
4. Make the smallest change that fixes it.

## Feature requests

Use the `add-a-feature` skill.

## Done means

- `python -m pytest -q` passes, and you showed the output.
- Every new behaviour has a test.
- `README.md` is updated when something a user sees has changed.
- The work is on its own branch (`fix/...` or `feature/...`), never on `main`.
- A pull request is open (`gh pr create`). Its title says what changed. Its body says what was asked, what you changed and which tests you ran.

## Never

- Merge a pull request, push to `main` or force-push.
- Paste, print or commit a token or key, or read `.env`.
