---
paths:
  - "**/test_*.py"
---

# Testing rules

- Never weaken or delete an assertion to make a test pass. Fix the code instead.
- Every test has a one-line docstring that says what it checks.
- Use fixed dates in tests (for example date(2026, 8, 1)), never date.today().
