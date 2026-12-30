# Start here: what Claude skills are and how to use them

Read this before the labs (about 15 minutes). It explains what a skill is, how Claude decides to
use one, and how to install a skill in claude.ai on a **Pro** plan and in **Claude Code**.

## 1. What a skill is

A **skill** is a folder that teaches Claude how to do one kind of task the same, good way every
time. At minimum it holds one file, `SKILL.md`:

```text
problem-framing/
└── SKILL.md          required: front matter (name, description) + instructions
```

A skill can also bundle reference files, templates and scripts that Claude opens only when needed.
Skill 21 in this library, `consulting-operating-system`, has one:

```text
consulting-operating-system/
├── SKILL.md
└── references/
    └── stage-checklists.md
```

Think of a skill as a playbook a senior consultant would hand a new joiner: when to use it, what to
ask for, the method, the quality bar, and what the finished output looks like.

## 2. How Claude uses a skill

Claude loads skills in three steps, so many skills can be installed without filling the context
window. This is called **progressive disclosure**.

| Step | What Claude reads | When |
|---|---|---|
| 1. Metadata | The `name` and `description` of every enabled skill | At the start of every conversation |
| 2. Instructions | The body of `SKILL.md` | Only when your request matches the description |
| 3. Resources | Bundled files such as `references/stage-checklists.md` | Only when the instructions point to them and the task needs them |

```mermaid
flowchart LR
    R["Your request"] --> M{"Matches a skill's<br/>description?"}
    M -- no --> N["Claude answers normally"]
    M -- yes --> L["Claude reads SKILL.md"]
    L --> X{"Needs a bundled file?"}
    X -- yes --> F["Claude opens that file"]
    X -- no --> O["Claude follows the method<br/>and output template"]
    F --> O
```

**The lesson:** the `description` is the trigger. If it is vague, Claude won't pick the skill.
If it says what the skill does **and** when to use it, with the words people really type, it will.

## 3. Skills compared with other ways to guide Claude

| Tool | Best for | Scope |
|---|---|---|
| A prompt | A one-off instruction | One message |
| Project instructions and files (claude.ai) | Background knowledge for one piece of work | Chats inside that Project |
| A skill | A repeatable method or procedure | Any chat where the skill is turned on, loaded only when relevant |
| An MCP connector | Reaching outside tools and data | Wherever the connector is enabled |

Skills and Projects work well together: put the case files in a Project, and let skills supply the
method.

## 4. Anatomy of `SKILL.md`

```markdown
---
name: problem-framing
description: Turns a vague business question into one sharp, decision-focused problem statement and a MECE issue tree of testable hypotheses. Use at the start of any consulting, strategy or transformation piece of work, ...
---

# Problem framing
## When to use
## Inputs to gather
## Ground rules
## Method
## Quality checks
## Output template
```

The front matter rules, from Anthropic's docs and the Agent Skills specification:

| Field | Rule |
|---|---|
| `name` | Required. Up to 64 characters. Lowercase letters, digits and hyphens only. Must match the folder name. Must not contain the words `anthropic` or `claude`. |
| `description` | Required. Up to 1,024 characters. No XML tags. Write it in the third person ("Builds ...") and say both what the skill does and when to use it. |
| Body | Instructions in Markdown. Keep it under 500 lines; move long reference material to separate files. |

Every skill in this library also uses the same six sections, so learners can read any of them
quickly. That is a house style, not a platform rule.

`package_skills.py` checks these rules for you:

```bash
python package_skills.py --check          # Windows: py package_skills.py --check
```

## 5. Install a skill in claude.ai (Pro plan)

Skills are available on the Free, Pro, Max, Ultra, Team and Enterprise plans and need code execution
turned on.

**Turn on code execution (once)**
1. Open **Settings > Capabilities**.
2. Turn on **Code execution and file creation**. In the newer settings layout it is called
   **Create and edit files**.

**Upload a skill**
1. Build the ZIP. From this folder:

   **Windows (PowerShell)**
   ```powershell
   cd "Training\Consulting-Skills"
   py package_skills.py skills\problem-framing
   ```
   **macOS (Terminal)**
   ```bash
   cd Training/Consulting-Skills
   python3 package_skills.py skills/problem-framing
   ```
   This writes `dist/problem-framing.zip`, with the skill folder at the root of the ZIP, which is
   what claude.ai expects.
2. In claude.ai, click **Plugins** in the sidebar (or go to claude.ai/plugins), click **Add**, then
   **Upload plugin**, and choose the ZIP.
   If your sidebar shows **Customize** instead, use **Customize > Skills > + > Create skill > Upload a skill**.
3. Make sure the skill is turned on in your skills list. The switch is next to the skill's name.

**Use it**
- Ask for the task in your own words. Claude uses an enabled skill when the request matches its
  description.
- If Claude doesn't pick it up, name it: `Use the problem-framing skill on the attached case.`
- Turn off skills you are not using, so Claude has fewer to choose between.

You don't need all 21. Upload the ones your lab or job needs. `python package_skills.py --all`
builds every ZIP at once if you want them all.

## 6. Install a skill in Claude Code

Claude Code reads skills from two places:

| Scope | Folder | Use it for |
|---|---|---|
| Personal | `~/.claude/skills/<skill-name>/SKILL.md` | Skills you want in every project on your machine |
| Project | `.claude/skills/<skill-name>/SKILL.md` inside a repository | Skills a team shares through version control |

Copy the folder; no ZIP is needed.

**macOS (Terminal), personal install**
```bash
mkdir -p ~/.claude/skills
cp -R skills/problem-framing ~/.claude/skills/
```
**Windows (PowerShell), personal install**
```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse skills\problem-framing "$HOME\.claude\skills\"
```

Then, in Claude Code:
- Run `/skills` to list your skills. If a new one doesn't appear, run `/reload-skills`.
- Run it directly with a slash command: `/problem-framing` followed by your request.
- Or just ask; Claude loads the skill when the request matches its description.

Personal skills don't load in Cowork or cloud sessions; use a project skill there.

## 7. Using the consulting skills well

- **Give it material.** The skills ask for inputs. Paste or attach the case, data or notes first.
- **Expect questions.** Each skill asks for at most three missing inputs at a time, or states its
  assumptions if you tell it to go ahead.
- **Check the quality bar.** Every skill ends with quality checks. Use them to review the output,
  just as a manager would review a junior consultant's work.
- **Chain them.** Each skill ends with "Works well with". Run them in that order, in the same chat,
  so each step builds on the last.
- **Keep data safe.** On a personal account, use made-up or public data only.

## 8. Review before you install

Pro accounts don't scan skills for you, so you are the reviewer. Before you install any skill,
from this library or anywhere else:

1. Read `SKILL.md` end to end. Does it do only what its description says?
2. Open every bundled file, especially scripts.
3. Look for anything that sends data elsewhere, such as web addresses or instructions to upload.
4. Install only from sources you trust.

The 21 skills here contain Markdown only: no scripts, no web addresses, no tool permissions.
Module 9's [Lab P4](../Enterprise%20Integration%20%26%20Deployment/Pro_Plan_Labs.md#lab-p4-94-you-are-the-scanner-20-min)
practises this review on a skill that is unsafe.

## Sources

Checked on 20 December 2026:
[Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude),
[How to create custom skills](https://support.claude.com/en/articles/12512198-use-custom-skills),
[Claude Code skills](https://code.claude.com/docs/en/skills),
[Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices),
[Agent Skills specification](https://agentskills.io/specification).
