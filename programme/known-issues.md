# Known issues

API, SDK and model changes that affect files in this repository, and what the course does about them.
Checked on December 14, 2026 against `anthropic` 2.20.0.

| Issue | Affects | Status |
|---|---|---|
| `claude-sonnet-4-5` was retired on November 30, 2026 | Root notebooks 001 to 004 | Fixed: now `claude-sonnet-5-5`, old value kept in a comment |
| `temperature`, `top_p` and `top_k` return 400 on API version 2026-10-21, and the 2.x Python SDK no longer accepts them (`TypeError`) | Chat helpers in root notebooks 004 to 0013, `scripts/run_generate_dataset.py` | Fixed: the line is commented out with an explanation; `004_temperature` has a note on effort and evals instead |
| On Claude 5.x models the first content block can be a thinking block, so `message.content[0].text` can fail | Root notebook chat helpers | Fixed: helpers read the first text block; the old line is kept as a comment |
| Claude Code Lab 1 checker reported a pass when pytest was missing or no tests ran | `Training/Claude-code/check_lab.py` | Fixed: Lab 1 fails with an install hint, and `run_all_checks.py` has a regression test for it |
| Notebooks load `.env` from `C:/AI-Training/Anthropic-learning/My-Anthropic-Training` | Root notebooks with `workspace_root` | Fixed: when that folder does not exist, the notebook uses the folder it was opened from |
| Older learner guides (`_v1`, `_v2`, no `_2026_Claude` suffix) still show `temperature` and older model names | Modules 2 to 6 | By design: kept for reference. Teach from the `_2026_Claude` file |
| `Training/Python-Labs-2026/requirements.txt` allows `anthropic>=0.70` | Python Labs | Install with `-c programme/constraints.txt` to get the tested 2.x version |
| Animated SVG diagrams have no pause control and ignore reduced-motion settings | Module images | Open: offer static exports or the slide versions for learners who need them |
| Model names, prices and certification details change | Everywhere | Check the models, pricing and certification pages before each cohort |
