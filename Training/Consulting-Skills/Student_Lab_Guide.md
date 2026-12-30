# Student lab guide: using consulting skills in Claude

Four labs, from uploading your first skill to writing your own. Labs A to C are core (about 85
minutes); Lab D is a stretch (25 minutes). Everything works on a **Claude Pro** plan, with no API
key and no paid usage.

Read [Start here: what Claude skills are](00_Start_Here_Skills_Guide.md) first.

## Before you start (5 minutes)

1. Sign in at claude.ai with your Pro account.
2. Open **Settings > Capabilities** and check that **Code execution and file creation** is on
   (it may be called **Create and edit files**). Skills need it.
3. Get the course files on your laptop and open a terminal in this folder:

   **Windows (PowerShell)**
   ```powershell
   cd "Training\Consulting-Skills"
   py --version
   ```
   **macOS (Terminal)**
   ```bash
   cd Training/Consulting-Skills
   python3 --version
   ```
   You need Python 3.10 or later. In the commands below, Windows users type `py` where macOS
   users type `python3`.
4. Check the skills pass their rules:
   ```bash
   python3 package_skills.py --check
   ```
   **Expected:** 21 lines that start with `OK`, then `All 21 skills passed.`

> **Keep it safe.** Use only the made-up [Corvane Freight case](case/corvane-freight-case.md) in
> these labs. Don't upload real client, employer or personal data to a personal Pro account.

---

## Lab A: your first skill in claude.ai (25 min)

**Goal:** upload a skill, see Claude use it, and see the difference it makes.

**Steps**

1. **Run the baseline first.** Start a new chat, attach or paste `case/corvane-freight-case.md`, and send:
   ```text
   Help me structure this problem before we start any analysis.
   ```
   Save the answer (copy it into a text file). This is your "without the skill" result.
2. **Review the skill.** Open [`skills/problem-framing/SKILL.md`](skills/problem-framing/SKILL.md)
   and read it end to end. Note the six sections and the output template.
3. **Package it.**
   ```bash
   python3 package_skills.py skills/problem-framing          # Windows: py package_skills.py skills\problem-framing
   ```
   **Expected:** `OK   problem-framing` and `Wrote dist/problem-framing.zip`.
4. **Upload it.** In claude.ai, click **Plugins** in the sidebar (or go to claude.ai/plugins),
   click **Add**, then **Upload plugin**, and choose `dist/problem-framing.zip`.
   If your sidebar shows **Customize**, use **Customize > Skills > + > Create skill > Upload a skill**.
   Check that its switch is on.
5. **Run it.** Start a **new** chat, attach the case again, and send the same prompt as step 1.
   If Claude doesn't use the skill, send:
   ```text
   Use the problem-framing skill on the attached case.
   ```
6. **Compare** the two answers using the skill's quality checks.

**What good looks like**

- The key question is one sentence with a decision verb, an owner and a date or horizon. For
  example: should Corvane's board approve a USD 35 million cold-chain investment over three years,
  and which actions restore operating margin above 6%?
- The issue tree separates **fixing the core** (price, cost, customer mix) from **growing into cold
  chain** (market attractiveness, ability to win, economics) and the **competitive threat** from the
  digital platform. Your branches may be worded differently; check they don't overlap.
- Hypotheses can be proved wrong, for example "Most of the margin fall comes from contracts that
  have not been repriced".
- It flags gaps instead of inventing numbers, such as whether the 30% chilled-volume promise is in
  writing.

**Discuss:** what did the skill add that your prompt alone did not? Which quality check did the
baseline fail?

---

## Lab B: chain three skills in a Project (35 min)

**Goal:** run a short engagement where each skill builds on the last, and review the work like a
manager.

**Steps**

1. **Package and upload three more skills**, the same way as Lab A:
   ```bash
   python3 package_skills.py skills/situation-assessment
   python3 package_skills.py skills/assumption-audit
   python3 package_skills.py skills/decision-memo
   ```
   Upload each ZIP and check all four skills are on.
2. **Create a Project** in claude.ai called `Corvane practice` and add `case/corvane-freight-case.md`
   to the Project's files. Start a chat inside the Project.
3. **Step 1, diagnose:**
   ```text
   Use the situation-assessment skill on the Corvane case in this project.
   ```
4. **Step 2, stress-test:** in the same chat:
   ```text
   Now use the assumption-audit skill on the board's cold-chain proposal, using what we found.
   ```
5. **Step 3, decide:** in the same chat:
   ```text
   Use the decision-memo skill to draft a memo to the board. Keep any figure we don't have as a placeholder.
   ```
6. **Review** each output against its skill's **Quality checks** section. Write down one thing to
   fix, then ask Claude to fix it.

**What good looks like**

- The situation assessment labels items as fact, estimate or opinion, and points out tensions,
  for example the board member's worry about the platform against the food producers' interest in
  cold chain.
- The assumption audit lists the chilled-volume promise, the 12 to 18 month pharma certification,
  the unknown certification cost and the truck cost premium, and rates at least one as a
  low-confidence, high-impact leap of faith with a cheap test (for example, ask for a signed letter
  of intent).
- The memo opens with the decision requested, includes "do nothing" as an option, and keeps missing
  figures as `[to confirm]` rather than making them up.

**Discuss:** where did the skills disagree with your own instinct? Which output would you send to
a client without changes, and why?

---

## Lab C: the same skills in Claude Code (25 min)

**Goal:** install skills as project skills, run one with a slash command, and save the output as a file.

You need Claude Code installed and signed in with your Pro account (see Module 7,
[Claude Code](../Claude-code/README.md)).

**Steps**

1. **Make a practice folder with project skills.** From this folder:

   **macOS (Terminal)**
   ```bash
   mkdir -p ~/corvane-practice/.claude/skills
   cp -R skills/problem-framing skills/decision-memo ~/corvane-practice/.claude/skills/
   cp case/corvane-freight-case.md ~/corvane-practice/
   cd ~/corvane-practice
   claude
   ```
   **Windows (PowerShell)**
   ```powershell
   New-Item -ItemType Directory -Force "$HOME\corvane-practice\.claude\skills" | Out-Null
   Copy-Item -Recurse skills\problem-framing, skills\decision-memo "$HOME\corvane-practice\.claude\skills\"
   Copy-Item case\corvane-freight-case.md "$HOME\corvane-practice\"
   cd "$HOME\corvane-practice"
   claude
   ```
2. **List the skills.** In Claude Code, run `/skills`. **Expected:** `problem-framing` and
   `decision-memo` are listed. If not, run `/reload-skills`.
3. **Run a skill directly:**
   ```text
   /problem-framing using corvane-freight-case.md. Save the result to problem-frame.md.
   ```
   Approve the file write when Claude Code asks.
4. **Let Claude choose the skill.** Without a slash command:
   ```text
   Draft a board decision memo on the cold-chain investment from corvane-freight-case.md and problem-frame.md. Save it to board-memo.md.
   ```
   Watch for Claude loading `decision-memo` on its own.
5. **Open both files** and check them against each skill's quality checks.

**What good looks like:** two Markdown files that follow the skills' output templates. The memo
puts the decision requested in its first lines.

**Discuss:** why put skills in `.claude/skills` inside a repository instead of in your personal
`~/.claude/skills` folder? (Hint: who else gets them, and how are changes reviewed?)

---

## Lab D: write and fix a skill (25 min, stretch)

**Goal:** learn the front matter rules by fixing a broken skill, then write one for your own job.

**Part 1: fix a broken skill (10 min)**

1. Run the checker on the broken skill:
   ```bash
   python3 package_skills.py lab/fix-me/Client-Interview-Notes
   ```
   **Expected:** `FIX  Client-Interview-Notes` and five problems.
2. Copy the folder to `lab/fix-me/interview-notes` and leave the original as it is. (Use a
   different name, not just lowercase: Windows and macOS treat `Client-Interview-Notes` and
   `client-interview-notes` as the same folder.) Then fix the copy:
   - Set `name: interview-notes`, so it is lowercase with hyphens and matches the folder.
   - Rewrite `description` in the third person, with no `<notes>` tag, and say when to use it.
     For example: `Turns raw client interview notes into a structured summary of facts, opinions,
     quotes and follow-ups. Use when the user shares interview notes or asks to write up a stakeholder interview.`
3. Run `python3 package_skills.py lab/fix-me/interview-notes` until it prints `OK`. Then improve
   the body using the six sections from the [template](lab/template/your-skill-name/SKILL.md).

Two edits fix all five problems: the new name fixes the first two, and one description rewrite
fixes the other three.

**Part 2: write your own (15 min)**

1. Copy [`lab/template/your-skill-name`](lab/template/your-skill-name/SKILL.md) to a new folder
   named after a task you do often at work, such as `steering-committee-update`.
2. Fill in every section. Make the description say **what** and **when**, with words people
   really type.
3. Check it: `python3 package_skills.py <your folder>`.
4. **Test it with three prompts:** two that should use the skill and one that should not. Upload
   it (claude.ai) or copy it into `.claude/skills` (Claude Code) and try all three. If it fires
   on the wrong prompt, or misses a right one, change the description and test again.

---

## Completion checklist

| Lab | You can show |
|---|---|
| A | A problem frame made with the skill, and one quality check the baseline failed |
| B | Three chained outputs in one Project, and one fix you asked for after review |
| C | `problem-frame.md` and `board-memo.md` made in Claude Code from project skills |
| D (stretch) | The fixed skill passing the checker, and your own skill tested with three prompts |

## Troubleshooting

| Problem | What to do |
|---|---|
| The upload is rejected | Run `package_skills.py` on the folder and fix what it lists. The ZIP must have the skill folder at its root. |
| Claude doesn't use the skill | Check the skill's switch is on and code execution is on, start a new chat, and name the skill in your prompt. |
| Claude uses the wrong skill | Turn off skills you are not using, or name the one you want. |
| `/skills` doesn't list the skill in Claude Code | Check the path is `.claude/skills/<name>/SKILL.md` (capital `SKILL.md`), then run `/reload-skills`. |
| Claude makes up numbers | Point it to the skill's ground rules: "Use placeholders for anything not in the case." |
| `py` or `python3` isn't found | Install Python 3.10 or later; see [Lab setup](../../programme/lab-setup.md). |
