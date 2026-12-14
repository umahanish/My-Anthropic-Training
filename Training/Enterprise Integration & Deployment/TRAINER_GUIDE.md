# Module 9 (Enterprise Integration & Deployment): Trainer Guide

**Audience:** IT professionals who will run, govern or advise on a Claude rollout: IT admins,
platform and security engineers, architects, team leads. Reading basic Python is enough; nobody
needs to be a developer.
**Format:** one full day (about 6 hours of contact time), or a half-day plus homework. Everything in
Parts A, B and D runs offline with **no API key and no pip install**. Only Lab 3.1 (Ask Your Org)
needs a Team or Enterprise organization.

## Learning outcomes
By the end, each participant can:
1. Draw the three surfaces (apps, Claude Code, API), their admin homes and the identity flow.
2. Work out who gets a feature, a connector and a spend limit, from the five governance rules.
3. Explain why enterprise search is permission-aware, and spot the shared-credential exception.
4. Review a skill or plugin: what the built-in scan does, what it misses, and what a human checks.
5. Choose a model and effort level for an API task with data, and explain the cost to finance.
6. Write a phased rollout plan with ordered admin steps, and defend it.

## The learning path

| Part | Material | Style |
|---|---|---|
| **A. Concepts** | [`00_Start_Here_Enterprise_Concepts.md`](00_Start_Here_Enterprise_Concepts.md) | Short lecture with the diagrams, then the checkpoint quiz |
| **B. Labs** | [`labs/`](labs/README.md) | Five offline labs; `check.py` gives instant feedback per step |
| **C. Workshops** | [Student guide](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md) | Group workshops and case studies, each paired with a lab |
| **D. Apply** | [`capstone/`](capstone/README.md) | A rollout plan for their own organization, with a rubric |

The workshops and labs pair up: discuss the decision in Part C, then prove it in Part B.

| Topic | Workshop (Part C) | Lab (Part B) |
|---|---|---|
| Model choice | 1. Assign the right model | Lab 1 |
| Enterprise search | 3. Explore Ask Your Org | Lab 3 |
| Skill safety | 4. Review before you install | Lab 4 (the same five skills) |
| Governance | 5. Design a rollout | Lab 2 (the same pilot, as a file to fix) |
| Claude Code at scale | 6. (stretch) | Lab 5 |

## Suggested timings (full day)

| Time | Block | Notes |
|---|---|---|
| 0:00 | Welcome, setup check | Everyone runs `python labs/check.py lab1 --step 1`. It should print `[TODO]`, not an error |
| 0:10 | **Part A** sections 1 and 2 | Draw the reference architecture on the whiteboard first, then show the SVG |
| 0:30 | Workshop 1 + **Lab 1** | Workshop first (opinions), then the lab (data). Ask who changed their mind |
| 1:20 | Break | |
| 1:30 | **Part A** section 3, Workshop 5 | Give groups 25 minutes on paper before any code |
| 2:00 | **Lab 2** steps 1 to 6 | Step 6 is the same pilot as Workshop 5: compare their paper design with the checker |
| 2:45 | Case studies (Part C section 2) | Read in pairs, 10 minutes; discuss NBIM's rollout mechanics |
| 3:10 | Lunch | |
| 3:55 | **Part A** section 4, **Lab 3** | Run the leak live before they fix it: it lands |
| 4:35 | **Part A** section 5, Workshop 4 + **Lab 4** | Workshop first; then show the same five skills as real folders |
| 5:15 | **Part D** capstone | Groups of 3; `print_matrix.py` for their design |
| 6:00 | Presentations and wrap-up | 5 minutes per group, scored with the rubric. Lab 5 as homework for engineers |

**Half-day version:** Part A sections 1 to 3 (30 min), Lab 1 (25 min), Workshop 5 + Lab 2 (60 min),
Lab 3 (30 min), capstone as homework.

## Before class
- On the classroom image: `python run_all_checks.py`. Every line must say PASS.
- Python 3.10 or later. No packages, no network.
- **Check the facts.** This module describes admin consoles that change often. The day before,
  re-read the help center articles on custom roles, skill and plugin scanning, enterprise search and
  Claude Code managed settings, and the pricing page. Update `labs/labkit.py` `PRICES` if prices moved.
- For Lab 3.1: an account in a Team or Enterprise org with Ask Your Org set up, or plan to demo it.
- Corporate laptops: the folder name has spaces and an `&`. On Windows, quote it:
  `cd "Training\Enterprise Integration & Deployment\labs"`.

## Live demo script for Part A (5 minutes)
1. `cd labs` and run `python solutions/lab2_governance.py`.
2. Point at **sam**: plain User role, and he has Claude Code. Ask the room why. (Built-in roles inherit every org feature.)
3. Point at **zoe**: in the Cowork pilot group, no Cowork. Ask why. (The org toggle is the ceiling.)
4. Point at **omar**: $500 when both his groups have lower limits. (His own limit wins, higher or lower.)
5. "In the admin console you never see these rules written down. By lunchtime you'll have written them."

## Answer keys
- **Part A quiz:** at the end of the concepts page, in a collapsed block.
- **Workshops:** suggested answers are in collapsed blocks in the student guide.
- **Labs:** reference answers in `labs/solutions/`, and the fixed data files next to them
  (`rollout_design.json`, `search_connectors.json`, `engineering_managed_settings.json`).
- **Lab checkpoint questions** (in `labs/README.md`):
  - Lab 1: Opus at low effort beats Sonnet at high effort on output cost because fewer thinking tokens;
    Haiku's price for 150K-token prompts jumps to $0.50 / $2.50; for `board_memo_autosend`, keep a human approval step.
  - Lab 2: sam inherits (custom role instead); a $50 own limit also wins; zoe's Cowork is off at the org.
  - Lab 3: the source systems decide; ask custom connector builders for per-user sign-in.
  - Lab 4: calendar-helper needs a human (the mailbox request); "needs no review" is social engineering;
    "Allow anyway" is per version, so a new version is scanned again.
  - Lab 5: deny wins; IT's model list is a policy, so merging would let users widen it; sign-in and
    bypass settings belong in managed settings, not in a repo anyone can edit.

## Where students get stuck

| Symptom | Usually | Quick fix |
|---|---|---|
| `ModuleNotFoundError: labkit` | Ran from the wrong folder | `cd` into `labs/` first |
| `[TODO] ... not written yet` after editing | Left the `raise NotImplementedError(...)` line in | Delete the `raise` line |
| Lab 1 step 1 fails only for Haiku | Used `>=` for the long-prompt rule | It's "over 100,000", so `>` |
| Lab 1 step 3 picks Sonnet for `architecture_draft` | Compared model names, not cost | Sort by `monthly_cost` |
| Lab 2 step 2 gives built-in members nothing | Checked custom roles for everyone | Built-in roles: rule 2, before roles |
| Lab 2 step 6 "fixed" by turning Claude Code off for the org | Broke Engineering | The checker catches it (requirement 1); fix roles, not the ceiling |
| Lab 3 step 5 "fixed" by deleting the HR wiki | Everyone loses the PTO policy | Change `auth` to `per_user` |
| Lab 4 step 3: secret finding appears twice | One finding per file | Check all files joined together, once |
| Lab 5 step 3: `maxEffortLevel` is "high" | Took the highest precedence | The lowest cap applies |
| JSON edits break the checker | Trailing comma or comment in JSON | JSON allows neither |

## Discussion questions
- Your CFO asks for "the best model for everyone". What do you answer, with which numbers?
- Which of your company's tools would you connect to enterprise search first, and which never?
- A popular open-source skill fails the scan. Who decides, and what do they look at?
- Engineering wants to manage its own Claude Code settings in the repo. Which settings can live there, and which must stay managed?
- What would make you pause a rollout after the pilot?

## Assessment
- **Formative:** the Part A quiz, the lab checkpoint questions, and `python labs/check.py all`
  (a student who passes Labs 1 to 4 has met outcomes 2 to 5).
- **Summative:** the capstone, scored with the rubric in [`capstone/README.md`](capstone/README.md)
  (20 points; 14 or more is a pass).

## Versions and sources
Checked 13 December 2026 with Python 3.13 (the labs need 3.10+). Product facts come from Anthropic's
help center (custom roles on Enterprise, skill and plugin scanning, enterprise search, Console
roles), the Claude Code settings docs, the API pricing page, the Anthropic Academy enterprise admin
playbook and model selection guidance, and Anthropic's customer stories (NBIM, Zapier, NRI). The labs
simplify on purpose: Lab 2 doesn't model the built-in Admin role or "Custom" connector settings, uses
the lowest limit when a member is in several groups with spend limits, and Lab 5's rule matcher is
simpler than Claude Code's own.

The older guide (`Claude_Course_Session9_Student_Lab_Guide.md`) and the PNGs in `images/` are kept
for reference; [`images/README.md`](images/README.md) lists what in them is out of date.
