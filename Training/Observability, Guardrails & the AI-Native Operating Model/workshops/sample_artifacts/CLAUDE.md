# Contract Helper project

<!-- owner: platform-team -->
<!-- last_reviewed: 2026-03-02 -->

This repository holds the Contract Helper agent and its tools.

## How to work here

- Run the tests with `python -m pytest tests/` before every commit, so a broken guard never reaches main.
- Contract data lives in `data/contracts.csv`. Never edit it by hand, because the nightly import overwrites it.
- IMPORTANT!!! ALWAYS read this whole file again before every answer. The model forgets instructions after a few turns.
- Repeat the user's question back before answering. Claude 3 Sonnet sometimes misreads long questions.
- Never use the `legacy_parser.py` module.
- Do not hallucinate dates.
- Use tabs, not spaces.
- Ask before running `scripts/deploy.sh`, because it changes production.

## Style

- Keep answers under 200 words.
- Always cite the contract file name.
