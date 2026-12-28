---
name: add-a-feature
description: Procedure for adding a small feature to this repository. Use when the request asks for new behaviour, such as a new option, a new rule or a new input.
---

1. Restate the expected behaviour in two or three sentences, including the edge cases (an unknown input, zero, a boundary value).
2. Check the scope. If the change needs more than three files or a new dependency, stop and ask before going on.
3. Read the existing code and tests and follow their patterns and names.
4. Write failing tests for the new behaviour first. Run them and show they fail.
5. Make the smallest change that makes them pass. Don't change the existing tests.
6. Update `README.md` so a user can see the new behaviour.
7. Run `python -m pytest -q` and show the output.
8. Branch, commit and open the pull request as `CLAUDE.md` says.
