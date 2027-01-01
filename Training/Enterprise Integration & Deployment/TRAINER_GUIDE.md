# Module 9 (Enterprise Integration & Deployment): Trainer Guide

**Audience:** IT professionals who will run, govern or advise on a Claude rollout: IT admins,
platform and security engineers, architects, team leads. Reading basic Python is enough; nobody
needs to be a developer.
**Format:** 5 hours of contact time, matched to topics 9.1 to 9.5, plus homework (Lab 5 and the
capstone). The Python labs run offline with **no API key and no pip install**.
**Students have Claude Pro only.** They can't open the admin console, roles, SSO, enterprise search
or skill scanning. So every Team and Enterprise feature is taught as a demo or a tour in words, an
offline Python lab, and a Pro lab in claude.ai ([`Pro_Plan_Labs.md`](Pro_Plan_Labs.md)).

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
| **C. Workshops** | [Student guide](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md), [handouts](Workshop_Handouts.md) | Group workshops and case studies, each paired with a lab |
| **P. Pro labs** | [`Pro_Plan_Labs.md`](Pro_Plan_Labs.md), [`pro_kit/`](pro_kit/) | Each topic hands-on in claude.ai with a Pro account |
| **D. Apply** | [`capstone/`](capstone/README.md) | A rollout plan for their own organization, with a rubric |

The workshops and labs pair up: discuss the decision in Part C, then prove it in Part B.

| Topic | Workshop (Part C) | Pro lab | Python lab (Part B) |
|---|---|---|---|
| 9.1 Model choice | Assign the right model | P1 | Lab 1 |
| 9.2 Use cases by role | Role table, three case studies | P2 | none |
| 9.3 Enterprise search | Who can find what | P3 | Lab 3 |
| 9.4 Skill safety | Review before you install | P4 | Lab 4 (the same five skills) |
| 9.5 Sharing and governance | Design the pilot | P5 | Lab 2 (the same pilot, as a file to fix) |
| Claude Code at scale (homework) | none | none | Lab 5 |

## Five-hour plan, matched to topics 9.1 to 9.5

| Time | Topic | Block | Notes |
|---|---|---|---|
| 0:00 | Setup | Pro sign-in, then `python check.py` in `labs/` | It should list the five labs with `0 of N steps pass`, not an error. Do [Start here](labs/README.md#start-here-your-first-10-minutes) step 5 (Lab 1 step 1) live together, so everyone sees a `[FAIL]` turn into a `[PASS]`. Draw the three surfaces (apps, Claude Code, API) on the whiteboard while people set up |
| 0:10 | **9.1** | Concepts §6 (10), Workshop 9.1 (15), Pro Lab P1 (10), Lab 1 (25) | Workshop first (opinions), then P1 (feel), then Lab 1 (data). Ask who changed their mind. Take 3 minutes of the concepts slot for the Opus 5.6 and Sonnet 5.6 news ([updates, item 1](December_2026_Updates.md#1-new-models-claude-opus-56-and-sonnet-56-21-december)) |
| 1:10 | **9.2** | Role table and case studies (15), Pro Lab P2 (15), discussion (10) | Pairs read one case study each and report back. P2 uses made-up data only |
| 1:50 | Break | 10 min | |
| 2:00 | **9.3** | Concepts §4 (5), Pro Lab P3 (20), Lab 3 (25) | Run the leak live before they fix it. If you have a Team or Enterprise org, demo Ask Your Org in 3 minutes |
| 2:50 | **9.4** | Concepts §5 (5), Workshop 9.4 (10), Pro Lab P4 (20), Lab 4 steps 1 to 4 (20) | Stress that Pro has no built-in scan. Step 5 of Lab 4 is for fast finishers. Close with the December cases ([updates, items 2 and 3](December_2026_Updates.md#2-real-case-about-10000-fake-skills-on-skillssh-21-to-23-december)) in the last 5 minutes of Lab 4 |
| 3:45 | **9.5** | Concepts §2-3 (5), Pro Lab P5 with the tour in words (15), Workshop 9.5 (15), Lab 2 step 6 (20) | Run the live demo script below at the start. Coders do Lab 2 steps 1 to 5 at home. Lab P5's new saved-logins question takes 3 minutes of its discussion |
| 4:40 | Wrap-up | Checkpoint quiz (10), homework briefing (10) | Homework: the capstone, and Lab 5 for engineers |
| 5:00 | End | | |

**If you run short of time:** keep the workshops and the Pro labs, and show the finished Python
labs from `labs/solutions/` instead of having everyone code them. The no-code steps (Lab 2 step 6,
Lab 3 step 5) still work on their own.

## Before class
- On the classroom image: `python run_all_checks.py`. Every line must say PASS.
- Python 3.10 or later. No packages, no network. Windows uses `py`, macOS uses `python3`.
- Ask every student to sign in to claude.ai with Pro, and to turn on **Settings > Capabilities >
  Code execution and file creation** (Lab P4's skill needs it).
- Tell students not to pick **Fable** in the Pro labs: on Pro it's paid with usage credits.
- Read [`December_2026_Updates.md`](December_2026_Updates.md) (10 minutes). It has the news from
  the week after 19 December and says where each item goes in the day.
- Do Labs P3 and P4 yourself once, the day before: menu names in claude.ai change. The upload path
  checked on 19 December 2026 is **Plugins > Add > Upload plugin** (older layout: **Customize >
  Skills > + > Create skill > Upload a skill**).
- **Check the facts.** This module describes admin consoles that change often. The day before,
  re-read the help center articles on custom roles, skill and plugin scanning, enterprise search and
  Claude Code managed settings, and the pricing page. Update `labs/labkit.py` `PRICES` if prices moved.
- Optional: if you have an account in a Team or Enterprise org with Ask Your Org set up, demo it
  in topic 9.3. If not, Pro Lab P3 and Lab 3 cover the same idea.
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

- **Pro labs** (in [`Pro_Plan_Labs.md`](Pro_Plan_Labs.md)):
  - P1: all three models can do the ticket task; Opus at High is slower and uses more of the usage limit.
  - P3: Sam can't answer the Nimbus question, both answer PTO (30 days), nobody gets salary bands
    until the HR file is added to Sam's Project. The person who set up the knowledge made the mistake.
  - P4: HIGH risk, renewal 1 March 2027, notice by 1 December 2026 (already passed on the day of
    class, which is a good discussion point). A scanner can't judge whether requested access fits the purpose.
  - P5: Pro shares by public link and can't share Projects; Team and Enterprise share inside the org
    by default and can share Projects with Can view or Can edit.

## Where students get stuck

| Symptom | Usually | Quick fix |
|---|---|---|
| `ModuleNotFoundError: labkit` | Ran from the wrong folder | `cd` into `labs/` first |
| `[TODO] ... not written yet` at the start | Nothing wrong: the step isn't written yet | Write it at the line the checker names, delete the `raise` line |
| `[TODO] ... not written yet` after editing | Left the `raise NotImplementedError(...)` line in, or didn't save | Delete the `raise` line and save |
| `[WAIT] ... uses monthly_cost from step 2` | Wrote a later step before an earlier one | Finish the step it names; the later code may already be right |
| `def pick_config(...): is missing or commented out` | Commented out the `def` line instead of the `raise` line | Put the `def` line back; only the `raise` line goes |
| A command prints nothing, not even `Module 9 lab checker` | `python` is the Microsoft Store shortcut, or the venv isn't active in this terminal | `python --version` to see; use `py`, or activate the venv |
| Lost, or joined late | Doesn't know which step is next | `python check.py` (no arguments) shows every lab's progress and where to start |
| Lab 1 step 1 fails only for Haiku | Used `>=` for the long-prompt rule | It's "over 100,000", so `>` |
| Lab 1 step 3 picks Sonnet for `architecture_draft` | Compared model names, not cost | Sort by `monthly_cost` |
| Lab 2 step 2 gives built-in members nothing | Checked custom roles for everyone | Built-in roles: rule 2, before roles |
| Lab 2 step 6 "fixed" by turning Claude Code off for the org | Broke Engineering | The checker catches it (requirement 1); fix roles, not the ceiling |
| Lab 3 step 5 "fixed" by deleting the HR wiki | Everyone loses the PTO policy | Change `auth` to `per_user` |
| Lab 4 step 3: secret finding appears twice | One finding per file | Check all files joined together, once |
| Lab 5 step 3: `maxEffortLevel` is "high" | Took the highest precedence | The lowest cap applies |
| JSON edits break the checker | Trailing comma or comment in JSON | JSON allows neither |
| `python` not found on Windows | Python launcher only | Use `py` |
| `python` opens the Microsoft Store | Windows app alias | Use `py`, or turn off the alias in Settings > Apps > Advanced app settings > App execution aliases |
| `cd` fails on the folder name | No quotes around a path with spaces and `&` | Put the whole path in double quotes |
| P4 upload fails | Folder name and `name:` in SKILL.md differ, or code execution is off | Run `make_skill_zip.py` (it checks the name), and turn on code execution in Settings > Capabilities |
| P4: Claude doesn't use the skill | Skill is off, or the prompt is vague | Turn it on in the skills list and name it in the prompt |
| P3: Sam's Project answers the Nimbus question | Finance file added by mistake | Check the Project's knowledge list |

## Discussion questions
- Your CFO asks for "the best model for everyone". What do you answer, with which numbers?
- Which of your company's tools would you connect to enterprise search first, and which never?
- A popular open-source skill fails the scan. Who decides, and what do they look at?
- A skill passed your review in November. Its author pushed a new version last night. What happens
  next in your process? (The skills.sh fakes changed two hours after publishing.)
- Opus 5.6 is off by default on Enterprise and the defaults change on 5 January 2027 unless an Owner
  opts out. Who in your company makes that call, and on what evidence?
- Engineering wants to manage its own Claude Code settings in the repo. Which settings can live there, and which must stay managed?
- What would make you pause a rollout after the pilot?

## Assessment
- **Formative:** the Part A quiz, the lab checkpoint questions, and `python labs/check.py all`
  (a student who passes Labs 1 to 4 has met outcomes 2 to 5).
- **Summative:** the capstone, scored with the rubric in [`capstone/README.md`](capstone/README.md)
  (20 points; 14 or more is a pass).

## Versions and sources
Checked 13 December 2026 with Python 3.13 (the labs need 3.10+); Pro plan facts and prices checked again on 19 December 2026.
News from 18 to 23 December 2026 (Opus 5.6 and Sonnet 5.6, the skills.sh fakes, two MCP server
advisories, saved logins) checked on 28 December 2026 and kept on one page,
[`December_2026_Updates.md`](December_2026_Updates.md), with its sources. Lab 1's benchmark still
uses the 5.5 models; `labs/labkit.py` lists the 5.6 prices too. Product facts come from Anthropic's
help center (custom roles on Enterprise, skill and plugin scanning, enterprise search, Console
roles), the Claude Code settings docs, the API pricing page, the Anthropic Academy enterprise admin
playbook and model selection guidance, and Anthropic's customer stories (NBIM, Zapier, NRI). The labs
simplify on purpose: Lab 2 doesn't model the built-in Admin role or "Custom" connector settings, uses
the lowest limit when a member is in several groups with spend limits, and Lab 5's rule matcher is
simpler than Claude Code's own.

The older guide (`Claude_Course_Session9_Student_Lab_Guide.md`) and the PNGs in `images/` are kept
for reference; [`images/README.md`](images/README.md) lists what in them is out of date.
