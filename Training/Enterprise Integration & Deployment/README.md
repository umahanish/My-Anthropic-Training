# Module 9: Enterprise Integration & Deployment (5 hours)

How organizations roll Claude out safely: choosing models, real use cases by role, enterprise
search, skill safety, and who gets access to what.

**Students only need a Claude Pro plan.** Team and Enterprise features (admin console, roles, SSO,
enterprise search, skill scanning) are taught three ways: a short demo or "tour in words", an
offline Python lab that works the rules out in code, and a Pro lab you do in claude.ai.

## Your five topics, and where each one lives

| Topic | Type | Learn it | Do it on Pro | Do it offline (Python) | Time |
|---|---|---|---|---|---|
| **9.1** Choosing the right Claude model for the task | Workshop | [Concepts §6](00_Start_Here_Enterprise_Concepts.md#6-choosing-models-data-not-opinion), [guide 9.1](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md#91-choosing-the-right-claude-model-for-the-task-workshop) | [Lab P1](Pro_Plan_Labs.md#lab-p1-91-feel-the-difference-between-models-and-effort-10-min) | [Lab 1](labs/README.md#lab-1-choose-the-model-with-data-25-min) | 60 min |
| **9.2** Claude in action: use cases by role | Case studies | [Guide 9.2](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md#92-claude-in-action-use-cases-by-role-case-studies): role table, Zapier, NBIM, NRI | [Lab P2](Pro_Plan_Labs.md#lab-p2-92-two-tasks-from-your-own-job-15-min) | none | 40 min |
| **9.3** Enterprise search & knowledge management | Lab | [Concepts §4](00_Start_Here_Enterprise_Concepts.md#4-enterprise-search-why-answers-differ-by-person), [guide 9.3](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md#93-enterprise-search-and-knowledge-management-lab) | [Lab P3](Pro_Plan_Labs.md#lab-p3-93-two-projects-that-act-like-two-teams-20-min) | [Lab 3](labs/README.md#lab-3-why-ask-your-org-gives-different-people-different-answers-30-min) | 50 min |
| **9.4** Safety best practices & validating skills for plugins | Workshop | [Concepts §5](00_Start_Here_Enterprise_Concepts.md#5-skills-and-plugins-review-before-people-install), [guide 9.4](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md#94-safety-best-practices-and-validating-skills-and-plugins-workshop) | [Lab P4](Pro_Plan_Labs.md#lab-p4-94-you-are-the-scanner-20-min) | [Lab 4](labs/README.md#lab-4-review-a-skill-before-people-install-it-30-min) | 55 min |
| **9.5** Team sharing, role-based access & governance | Workshop | [Concepts §2-3](00_Start_Here_Enterprise_Concepts.md#3-governance-what-may-they-do), [guide 9.5](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md#95-team-sharing-role-based-access-and-governance-workshop) | [Lab P5](Pro_Plan_Labs.md#lab-p5-95-sharing-on-pro-versus-sharing-in-a-company-15-min) | [Lab 2](labs/README.md#lab-2-who-gets-what-in-an-enterprise-org-40-min) | 55 min |

Plus 10 minutes of setup, a 10-minute break and a 20-minute wrap-up: 5 hours in all. The
minute-by-minute plan is in the [trainer guide](TRAINER_GUIDE.md#five-hour-plan-matched-to-topics-91-to-95).
Homework: [Lab 5](labs/README.md#lab-5-stretch-claude-code-managed-settings-30-min) (Claude Code
managed settings) and the [capstone](capstone/README.md) (a rollout plan for your own organization).

**Updated 28 December 2026:** [what changed after 19 December](December_2026_Updates.md) (Opus 5.6
and Sonnet 5.6, fake skills on skills.sh, two MCP server advisories, saved logins on personal plans).
Each item fits inside the existing plan.

```mermaid
flowchart LR
    A["Learn<br/>concepts page"] --> W["Discuss<br/>workshop or case study"]
    W --> P["Try it on Pro<br/>Labs P1-P5"]
    W --> L["Prove it in code<br/>Labs 1-4"]
    P --> C["Homework<br/>capstone"]
    L --> C
```

## Setup (10 minutes, before class)

You need a Claude Pro account and Python 3.10 or later. No `pip install`, no API key, no internet
for the Python labs.

**First time with the Python labs?** Go straight to
[Start here: your first 10 minutes](labs/README.md#start-here-your-first-10-minutes) in the labs
README. It walks you from opening the folder to your first `[PASS]`.

**Windows (PowerShell)**
```powershell
cd "Training\Enterprise Integration & Deployment\labs"
python --version                   # 3.10 or later
python check.py                    # says where to start and how far you are in each lab
python check.py lab1 --step 1      # [TODO] here is correct: step 1 isn't written yet
```

**macOS (Terminal)**
```bash
cd "Training/Enterprise Integration & Deployment/labs"
python3 --version                  # 3.10 or later
python3 check.py                   # says where to start and how far you are in each lab
python3 check.py lab1 --step 1     # [TODO] here is correct: step 1 isn't written yet
```

The quotes around the folder name matter: it has spaces and an `&`. In the rest of this module,
commands are written as `python ...`. On Windows, `python` and `py` both work: use `python` inside a
virtual environment (venv) or whenever `python --version` prints a version, and `py` if `python` isn't
found. On macOS, type `python3`. Trainers: `python run_all_checks.py`, from this folder, checks every
lab, the student paths and the links before class (every line should say PASS).

## Files

| File | What it is |
|---|---|
| [`00_Start_Here_Enterprise_Concepts.md`](00_Start_Here_Enterprise_Concepts.md) | The big picture in plain language, diagrams, glossary and quiz (30 min read) |
| [`Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md`](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md) | Topics 9.1 to 9.5: workshops, case studies, role table, links to every lab |
| [`Pro_Plan_Labs.md`](Pro_Plan_Labs.md) | Labs P1 to P5: each topic hands-on in claude.ai with a Pro account |
| [`Workshop_Handouts.md`](Workshop_Handouts.md) | One printable handout per topic, with discussion questions |
| [`labs/`](labs/README.md) | Labs 1 to 5 in Python, with a checker that says PASS or what to fix |
| [`pro_kit/`](pro_kit/) | Made-up Acme files for Lab P3, a sample contract and the skill packager for Lab P4 |
| [`capstone/`](capstone/README.md) | Homework: a rollout plan for your own organization, with a rubric |
| [`Enterprise_Cheat_Sheet.md`](Enterprise_Cheat_Sheet.md) | One page to keep |
| [`December_2026_Updates.md`](December_2026_Updates.md) | What changed after 19 December: Opus 5.6 and Sonnet 5.6, fake skills on skills.sh, two MCP server advisories, saved logins |
| [`TRAINER_GUIDE.md`](TRAINER_GUIDE.md) | For trainers: the 5-hour plan, demo script, answer keys, sticking points |
| `run_all_checks.py` | Trainer pre-flight: solutions pass, starters fail cleanly, links resolve, the packager works |
| `images/` | SVG diagrams (current) and the 2025 PNGs (kept; see [`images/README.md`](images/README.md)) |
| `Claude_Course_Session9_Enterprise_Integration_Slides.pptx` | Slide deck (December 2026; doesn't show the Pro labs yet) |
| `Claude_Course_Session9_Student_Lab_Guide.md` | The 2025 guide, kept for reference |
