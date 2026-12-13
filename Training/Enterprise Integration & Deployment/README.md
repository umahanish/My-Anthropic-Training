# Module 9: Enterprise Integration & Deployment

How to roll Claude out across an organization: identity, who gets what, enterprise search, skill
safety, model and cost choices, Claude Code at scale, and the rollout plan. Follow the four parts in order:

| Part | Start with | Time |
|---|---|---|
| **A. Concepts** | [`00_Start_Here_Enterprise_Concepts.md`](00_Start_Here_Enterprise_Concepts.md): the big picture in plain language, diagrams, quiz | 30 min |
| **B. Labs** | [`labs/README.md`](labs/README.md): five offline labs with a step checker (no API key) | 2.5 h |
| **C. Workshops** | [`Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md`](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md): group workshops, case studies (Zapier, NBIM, NRI), live Ask Your Org | 1.5 h |
| **D. Apply** | [`capstone/README.md`](capstone/README.md): a rollout plan for your own organization, with a rubric | 60-90 min |

Also: [`Enterprise_Cheat_Sheet.md`](Enterprise_Cheat_Sheet.md) (one page) and, for trainers,
[`TRAINER_GUIDE.md`](TRAINER_GUIDE.md) (timings, demo script, answer keys, sticking points, assessment).

```mermaid
flowchart LR
    A["A. Concepts<br/>what and why"] --> B["B. Labs<br/>prove it in code"]
    B --> C["C. Workshops<br/>decide as a team"]
    C --> D["D. Capstone<br/>your own rollout plan"]
    B <-.->|"each workshop has<br/>a matching lab"| C
```

## Quick start
```bash
cd "Training/Enterprise Integration & Deployment"
python run_all_checks.py                 # trainer pre-flight: PASS/FAIL for everything
cd labs
python check.py lab1 --step 1            # start Lab 1
```
Python 3.10 or later. No `pip install`, no API key, no internet: the labs are built to run on a
locked-down corporate laptop.

## Files
| File | What it is |
|---|---|
| `00_Start_Here_Enterprise_Concepts.md` | Part A: concepts, Mermaid diagrams, glossary, quiz |
| `labs/` | Part B: `lab1`..`lab5` starters, `check.py`, `labkit.py`, `data/`, `solutions/` |
| `Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md` | Part C: workshops and case studies (updated December 2026) |
| `capstone/` | Part D: brief and rubric, a worked example plan, `example_design.json`, `print_matrix.py` |
| `Enterprise_Cheat_Sheet.md` | One page to keep |
| `TRAINER_GUIDE.md` | For trainers |
| `run_all_checks.py` | Trainer pre-flight: solutions pass, starters fail cleanly, links resolve |
| `images/` | SVG diagrams (current) and the 2025 PNGs (kept; see `images/README.md`) |
| `Claude_Course_Session9_Student_Lab_Guide.md` | The 2025 guide, kept for reference |
