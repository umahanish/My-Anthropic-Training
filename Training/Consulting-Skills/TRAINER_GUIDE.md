# Trainer guide: Consulting Skills Library

A 2-hour session (plus a 25-minute stretch) that teaches how Claude skills work by using 21
consulting skills on one fictional case. Every lab runs on a **Pro** plan.

## Before the session

| When | Do this |
|---|---|
| 1 week before | Ask learners to confirm they have Claude Pro, Python 3.10 or later, and Claude Code signed in (Module 7 setup). |
| 1 day before | Run `python run_all_checks.py` in this folder. Expect `N/N checks passed.` |
| 1 day before | Upload `problem-framing` to your own Pro account and run Lab A once, so you have a sample answer to show. Menus move often; note the current button names. |
| On the day | Have the [Corvane case](case/corvane-freight-case.md) open, and a sample Lab A answer ready in case the classroom network is slow. |

## Session plan

| Time | Block | Notes |
|---|---|---|
| 0:00 | Why skills (10 min) | A prompt is one-off; a Project holds knowledge; a skill holds a **method**. Show one `SKILL.md`. |
| 0:10 | How skills load (10 min) | Draw the three steps from the [guide](00_Start_Here_Skills_Guide.md#2-how-claude-uses-a-skill). Key point: the description is the trigger. |
| 0:20 | Lab A (25 min) | Insist on the baseline run first; the comparison is the lesson. |
| 0:45 | Debrief A (5 min) | Ask two learners which quality check the baseline failed. |
| 0:50 | Lab B (35 min) | Chaining in a Project. Circulate and ask "would you send this to a client?" |
| 1:25 | Break (5 min) | |
| 1:30 | Lab C (25 min) | Claude Code project skills and `/skill-name`. |
| 1:55 | Wrap-up (5 min) | Review the completion checklist. Set Lab D as homework if time is short. |
| Stretch | Lab D (25 min) | Fix a broken skill, then write one for their own job. |

## Talking points

- **Skills encode judgment, not just steps.** Each skill has ground rules (no invented numbers,
  label assumptions) and quality checks. That is what separates consulting-grade output from a
  generic answer.
- **The description does the routing.** Claude sees only names and descriptions until a request
  matches. Ask: "what words would a colleague actually type?"
- **Small, composable skills beat one giant prompt.** Twenty focused skills plus one conductor
  (`consulting-operating-system`) mirror how a consulting team divides work.
- **Progressive disclosure.** Skill 21 keeps its checklists in `references/`; Claude opens them
  only when closing a stage. Long material goes in files, not in `SKILL.md`.
- **You are the scanner on Pro.** Link back to Module 9 Lab P4: read every skill before you install it.

## Answers to the discussion questions

**Lab A: what did the skill add?** Usually a single decision-focused question, a structured MECE
tree, testable hypotheses, and an explicit list of gaps. Baseline answers tend to list topics
rather than hypotheses, and rarely separate symptoms from causes.

**Lab B: what to fix?** Common fixes: an issue that is really an opinion labelled as fact; a
leap-of-faith assumption with no kill criterion; a memo that buries the recommendation.

**Lab C: why project skills?** Everyone who clones the repository gets the same skills, changes go
through pull requests and review, and the skills stay tied to the work they support. Personal
skills suit an individual's habits, and they don't load in Cowork or cloud sessions.

**Lab D: why third person?** The description is added to Claude's system prompt; Anthropic's best
practice guide says first or second person can cause discovery problems.

## Common problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Upload button missing | The sidebar layout differs by account | Try **Plugins > Add > Upload plugin**, or **Customize > Skills > + > Create skill > Upload a skill**. |
| Skill never triggers | Code execution off, skill switched off, or an old chat | Turn both on and start a new chat; name the skill in the prompt. |
| Upload rejected | ZIP built by hand with files at the root | Rebuild with `package_skills.py`; it puts the folder at the root. |
| Claude invents figures | The learner asked for "numbers" without data | Point to the ground rules; ask for placeholders. |
| `/skills` empty in Claude Code | Wrong folder, or `skill.md` in lower case | Path must be `.claude/skills/<name>/SKILL.md`; run `/reload-skills`. |
| Learners want to use real client work | Natural for consultants | Not on a personal Pro account. Use the case; discuss Team or Enterprise for real work (Module 9). |

## Assessing completion

Use the completion checklist at the end of the [student lab guide](Student_Lab_Guide.md#completion-checklist).
A learner completes the session with Labs A, B and C. Lab D is evidence for the "create a skill"
objective in Module 7 or Module 9.

## Extending the library

1. Copy [`lab/template/your-skill-name`](lab/template/your-skill-name/SKILL.md) into `skills/`.
2. Fill in all six sections and add the skill to the table in [README.md](README.md).
3. Update `EXPECTED_COUNT` in `run_all_checks.py`, then run it until everything passes.
