# Claude Certified Architect Programme: Programme Guide

This is the front door for running the course as a corporate training programme. It ties the ten
modules in [`Training/`](../Training) together with one audience statement, one set of measurable
objectives, delivery formats, assessments, completion criteria and an evaluation plan.

Nothing in the modules was removed or rewritten to build this guide. It points to the current file for
each module and adds what a training buyer, an L&D team or a co-trainer expects to find.

| Document | What it is for |
|---|---|
| [Learning objectives](learning-objectives.md) | Measurable objectives per module, with Bloom level and how each is assessed |
| [Lab setup](lab-setup.md) | Learner and trainer machine setup, corporate network notes, offline mode |
| [Trainer delivery checklist](trainer-delivery-checklist.md) | What to do 2 weeks, 1 week, 1 day before, on the day and after |
| [Known issues](known-issues.md) | API and SDK changes that affect older files, and how the course handles them |
| [Pre-course diagnostic](assessments/pre-course-diagnostic.md) | 15 questions to place learners and set the pace (not graded) |
| [Post-course assessment](assessments/post-course-assessment.md) | 25 questions, pass mark 70% |
| [Answer key](assessments/answer-key.md) | Answers and rationale for both assessments (keep it private for real cohorts) |
| [Feedback form](assessments/feedback-form.md) | End-of-module and end-of-programme feedback (Kirkpatrick level 1) |
| [`run_all_checks.py`](run_all_checks.py) | Runs every offline check in the repository in one command |
| [`constraints.txt`](constraints.txt) | Package versions the checks were last run with |

## Who this programme is for

**Primary audience:** software engineers, solution and enterprise architects, and technical leads who
will design, build or approve Claude-based systems in their organisation.

**Also suitable for:** platform and DevOps engineers (Modules 4, 6, 7, 9, 10), and technical product
owners and AI programme leads (Modules 1, 2, 3, 8, 9, 10, without the coding stretch labs).

**Not designed for:** non-technical business users as a whole programme. They can take the
Foundations track below.

## Prerequisites

| Area | Expected level | How to check |
|---|---|---|
| Python | Can read and edit a 100-line script, create a virtual environment, install packages | Pre-course diagnostic, questions 1 to 3 |
| Web basics | REST, JSON, HTTP status codes, environment variables | Questions 4 to 6 |
| Git | Clone, branch, commit, open a pull request | Question 7 |
| Cloud | Helpful, not required. Module 9 assumes awareness of IAM and network controls | Question 8 |
| GenAI | None. Module 1 starts from zero | Questions 9 to 15 place learners |

Accounts: a Claude account for every learner (Modules 1, 2, 7), an Anthropic API key or Console sign-in
per learner or per cohort (Modules 3 to 10), and a Voyage AI key for the embedding stretch labs in
Module 5. Most labs also run offline; see [Lab setup](lab-setup.md#offline-mode).

## Modules

Hours are the syllabus hours from `Training/Course-Materials-2026/CCA_Syllabus_v3.0_2026.docx`. The
trainer guides for Modules 6 to 10 plan a full day each (about 6 to 7 hours of contact time), so plan
for the higher figure when every stretch lab is taught. The Module 2 facilitator guide also plans a full
day (about 6 hours of teaching), and Module 1 with every core lab in both parts comes to about 7 hours;
each module card says how to fit the syllabus hours.

| # | Module | Hours | Current learner guide | Trainer material | Offline checks | Assessed output |
|---|---|---|---|---|---|---|
| 1 | AI Fluency Foundations | 4 | [GenAI Foundations guide](../Training/GENAI-AI-ML/Claude_Course_Session1_GenAI_Foundations_Student_Guide.md), [AI Fluency workbook](../Training/AI-Fluency/AI_Fluency_Lab_Workbook_Live_in_Claude_2026_Claude.md) | [Module card](../Training/GENAI-AI-ML/README.md), [AI Fluency card](../Training/AI-Fluency/README.md), [cold open cue card](../Training/AI-Fluency/Trainer_Cue_Card_Cold_Open.md), slide deck, [GenAI slide deck](../Training/GENAI-AI-ML/GenAI_Foundations_Session1_Slides.pptx) | none (no-code module) | Knowledge check, 4D capstone |
| 2 | Claude Platform Mastery | 5 | [Session 2 guide](../Training/Claude-Platform-Mastery/Claude_Course_Session2_Student_Lab_Guide_2026_Claude.md) | [Module card](../Training/Claude-Platform-Mastery/README.md), [facilitator guide](../Training/Claude-Platform-Mastery/Claude_Course_Session2_Facilitator_Guide.md), [slide deck](../Training/Claude-Platform-Mastery/Claude_Course_Session2_Platform_Mastery_Slides.pptx) | none (works in Claude apps) | Lab sign-off |
| 3 | Prompt Engineering & Evaluation | 5 | [Session 3 guide](../Training/Prompt-Engineering-and-Evaluation/Claude_Course_Session3_Student_Lab_Guide_2026_Claude.md) | [Module card](../Training/Prompt-Engineering-and-Evaluation/README.md), [slide deck](../Training/Prompt-Engineering-and-Evaluation/Claude_Course_Session3_Prompt_Engineering_Slides.pptx) | Python Labs `lab03` (`--mock`) | Eval harness (Lab 7.1) |
| 4 | Building with the Claude API | 6 | [Session 4 guide](../Training/Building%20with%20the%20Claude%20API/Claude_Course_Session4_Student_Lab_Guide_2026_Claude.md) | [Module card](../Training/Building%20with%20the%20Claude%20API/README.md), [slide deck](../Training/Building%20with%20the%20Claude%20API/Claude_Course_Session4_Claude_API_Slides.pptx) | Python Labs `lab04` (`--mock`), root notebooks | Project: analyse the course dataset |
| 5 | RAG & Knowledge Architecture | 4 | [Session 5 guide](../Training/RAG/Claude_Course_Session5_Student_Lab_Guide_2026_Claude.md) | [Module card](../Training/RAG/README.md), [slide deck](../Training/RAG/Claude_Course_Session5_RAG_Slides.pptx) | Python Labs `lab05` | End-to-end RAG (Lab 6.1) |
| 6 | Model Context Protocol | 5 | [Session 6 guide](../Training/MCP/Claude_Course_Session6_Student_Lab_Guide_2026_Claude.md) | [README](../Training/MCP/README.md), [trainer guide](../Training/MCP/TRAINER_GUIDE.md), [slide deck](../Training/MCP/Claude_Course_Session6_MCP_Slides.pptx) | `Training/MCP/run_all_checks.py` | Capstone: IT helpdesk server |
| 7 | Claude Code & Developer Toolchains | 6 | [Session 7 guide](../Training/Claude-code/Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md) | [README](../Training/Claude-code/README.md), [trainer guide](../Training/Claude-code/TRAINER_GUIDE.md), [slide deck](../Training/Claude-code/Claude_Course_Session7_Claude_Code_Slides.pptx) | `Training/Claude-code/run_all_checks.py` | Capstone with `check_capstone.py` |
| 8 | Agentic Systems & Workflow Architecture | 5 | [Session 8 guide](../Training/Agentic%20Systems%20%26%20Workflow%20Architecture/Claude_Course_Session8_Student_Lab_Guide_2026_Claude.md) | [README](../Training/Agentic%20Systems%20%26%20Workflow%20Architecture/README.md), [trainer guide](../Training/Agentic%20Systems%20%26%20Workflow%20Architecture/TRAINER_GUIDE.md), [slide deck](../Training/Agentic%20Systems%20%26%20Workflow%20Architecture/Claude_Course_Session8_Agentic_Systems_Slides.pptx) | `run_all_checks.py` in the module | Capstone: triage agent |
| 9 | Enterprise Integration & Deployment | 4 | [Session 9 guide](../Training/Enterprise%20Integration%20%26%20Deployment/Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md) | [README](../Training/Enterprise%20Integration%20%26%20Deployment/README.md), [trainer guide](../Training/Enterprise%20Integration%20%26%20Deployment/TRAINER_GUIDE.md), [slide deck](../Training/Enterprise%20Integration%20%26%20Deployment/Claude_Course_Session9_Enterprise_Integration_Slides.pptx) | `run_all_checks.py` in the module | Capstone: design and rollout plan, scored with a rubric |
| 10 | Observability, Guardrails & AI-Native Operating Model | 5 | [Session 10 guide](../Training/Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/Claude_Course_Session10_Student_Lab_Guide_2026_Claude.md) | [README](../Training/Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/README.md), [trainer guide](../Training/Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/TRAINER_GUIDE.md), [slide deck](../Training/Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/Claude_Course_Session10_Observability_Guardrails_Slides.pptx) | `run_all_checks.py` in the module | Capstone with [rubric](../Training/Observability%2C%20Guardrails%20%26%20the%20AI-Native%20Operating%20Model/capstone/RUBRIC.md) |
| | **Total** | **49** | | | | |

The syllabus states 48 hours; the module hours above add up to 49. Confirm the figure you quote to a
client against the version of the syllabus you send them.

Older versions of each learner guide (`_v1`, `_v2`, files without `_2026_Claude`) are kept for reference.
Teach from the file in the table.

The shared code labs in [`Training/Python-Labs-2026`](../Training/Python-Labs-2026/README.md) support
Modules 3 to 10 and all run offline with `--mock` or `--test`. The notebooks in the repository root
(`001` to `0013`, `RAG.ipynb`, `mcp.ipynb`) are self-study companions to Modules 3 to 6.

**Anthropic Engineering visual guide:** [`Training/Anthropic-Engineering-Visual-Guide`](../Training/Anthropic-Engineering-Visual-Guide/README.md)
maps 22 articles from Anthropic's engineering blog and the Anthropic Institute to Modules 4 to 10, with a diagram card and a 10-minute
teaching plan for each article the modules do not already cover.

**Combined day for Modules 6 and 8:** [`session-plan-mcp-and-agentic-architecture.md`](session-plan-mcp-and-agentic-architecture.md) teaches MCP and agent architecture in one 6-hour day, with the Module 6 quick lab and the Module 8 MCP architecture lab.

## Delivery formats

| Format | Modules | Shape | Good for |
|---|---|---|---|
| Full programme, part time | 1 to 10 | 10 sessions of 4 to 6 hours, one module each, over 5 to 10 weeks | Teams that keep doing their day jobs |
| Full programme, bootcamp | 1 to 10 | 6 days of about 8 hours (Day 1: M1 and M2; Day 2: M3 and M4 start; Day 3: M4 project and M5; Day 4: M6 and M7 start; Day 5: M7 and M8; Day 6: M9, M10 and capstone presentations) | Cohorts released full time |
| Foundations track | 1, 2, 3 | 2 days, labs in the Claude apps only | Business analysts, product owners, managers |
| Builder track | 3, 4, 5, 6, 8 | 4 days | Developers who already use Claude |
| Architect track | 1, 8, 9, 10 | 2.5 days, design workshops and capstones, coding labs as homework | Architects and technical leads |
| Executive briefing | Parts of 1, 8, 9, 10 | Half a day, demos only, no labs | Sponsors and decision makers |

Plan 1 trainer for up to 16 learners in coding modules, and add a lab assistant above that.

## Assessment and completion

| Instrument | When | Pass condition |
|---|---|---|
| [Pre-course diagnostic](assessments/pre-course-diagnostic.md) | Before Day 1 | Not graded. Used to place learners and pair them |
| Module labs | Each module | Every core (🟢) lab completed. Where a module has `check_lab.py` or `run_all_checks.py`, the learner's own run passes; otherwise the trainer signs off the lab |
| Module project or capstone | Modules 4, 6 to 10 | Meets the capstone's own checker or rubric |
| [Post-course assessment](assessments/post-course-assessment.md) | Last session | 70% or more (18 of 25) |
| Attendance | Throughout | 80% of contact hours |

**Course completion certificate:** issued by the trainer when all five conditions are met. It certifies
that the learner completed this programme. It is not an Anthropic certification.

## Certification mapping

Anthropic announced four role-based Claude certifications on July 23, 2026: Claude Certified
Associate: Foundations, Claude Certified Developer: Foundations, Claude Certified Architect:
Foundations and Claude Certified Architect: Professional. The announcement says the exams are
proctored, delivered through Pearson, and open only to members of the Claude Partner Network
([announcement](https://www.claude.com/blog/four-role-based-claude-certifications), checked
December 14, 2026). Check eligibility and the current exam guide before you promise a client that
learners can sit an exam.

| Certification | Most relevant modules | Notes |
|---|---|---|
| Claude Certified Associate: Foundations | 1, 2, 3 | Foundations track |
| Claude Certified Developer: Foundations | 3, 4, 5, 6, 7 | Builder track plus Module 7 |
| Claude Certified Architect: Foundations | 1 to 10 | Full programme |
| Claude Certified Architect: Professional | 1 to 10, with every capstone | Full programme plus real project experience |

This mapping is the course author's, made from the module content. It has not been reviewed against
Anthropic's official exam guides. Update it once you have the exam guides.

## Evaluating the programme

| Level | What we measure | Instrument |
|---|---|---|
| 1. Reaction | Relevance, pace, trainer, labs | [Feedback form](assessments/feedback-form.md) after each module and at the end |
| 2. Learning | Gain from diagnostic to post-course score; lab and capstone results | Diagnostic, post-course assessment, checkers and rubrics |
| 3. Behaviour | Learners use the practices at work | Manager check-in 30 and 90 days after the course: one shipped eval suite, MCP server, agent or guardrail each |
| 4. Results | Business outcome agreed with the sponsor before the course | For example hours saved on a named workflow, incidents caught by evals, time to first production use case |

Agree the level 3 and 4 measures with the sponsor in the kickoff call. They are hard to add afterwards.

## Checking the repository

```bash
python programme/run_all_checks.py
```

This runs every module's offline checks, the Python Labs in mock mode, a syntax and SDK-signature check of
the root notebooks, and a check that the relative links in this folder resolve. No API key is needed.
Missing packages are reported as skipped, with the command that installs them. The same command runs on
every pull request (see `.github/workflows/course-checks.yml`).
