# Trainer notes: Lesson 7.4b, model routing with subagents

**Slot:** after Lab 4 (Subagents), before or alongside topic 7.7 (Advanced Context Control). **Total:** 45 minutes.

## Before class

1. Run the pre-flight from this folder: `python run_all_checks.py`. Expect all checks to pass.
2. Do the lab once yourself on a Pro account, end to end, so you know how long the Opus reviewer takes to answer.
3. Have the original "Claude Code subagent tip" screenshot ready to show. Students have often seen it on social media.

## Timing

| Minutes | What | How |
|---|---|---|
| 0-5 | Show the screenshot | Ask: "Which parts of this do you think are real?" Take guesses. |
| 5-12 | Lesson sections 1-3 | Why model routing saves usage; walk the diagram; one subagent file on screen. |
| 12-15 | Section 4, the fact check | Reveal the table. Make the point: check flags in the docs before you copy a set-up. |
| 15-45 | Lab | Circulate during Step 4. Run the debrief table in Step 5 with the room. |

## Key messages

- **Opus is the default on Pro for a reason.** This lesson isn't "never use Opus". It's "use Opus where judgement matters and smaller models where it doesn't".
- **Subagents still use the plan's limit.** Every subagent request counts toward the same Pro usage limit as the main session. The saving comes from Haiku being lighter, not from subagents being free.
- **Read-only tools are what make the reviewer an advisor.** The description asks it to only advise; the missing `Edit` and `Write` tools make sure it can't do anything else. Link this to "advisory versus enforced" from the Concepts page.
- **Worktrees start from committed code.** That's a feature: the auditor proves the commit works on its own, which catches files someone forgot to commit.

## About the advisor tool in the screenshot

The advisor tool (`/advisor opus`, `advisorModel` setting, hidden `--advisor` flag) is real, and it's exactly the "Opus on call" box in the picture. It is **deprecated** and turns off on **5 January 2027** for Claude subscriptions and Console accounts (20 January 2027 for Enterprise billed through AWS Marketplace). Anthropic's docs recommend a single strong model with `/model` instead.

- Don't build student work on it. The lab uses an Opus reviewer subagent, which does the same job and keeps working.
- If you teach before 5 January 2027 you may demo it once: `claude --model sonnet --advisor opus`, then watch for the `Advising` line in the transcript and press `Ctrl+O` to read the advice. After that date it will do nothing unless `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR=1` is set, which needs Claude Code v2.1.353 or later.
- Source: [Claude Code docs, advisor](https://code.claude.com/docs/en/advisor).

## About the "JEV fork layer"

Jev is a separate paid decision model from TypeSafe AI, launched September 2026. It is not part of Claude Code or Anthropic. People wire it in with their own hooks or scripts that call its API, and then route on its confidence scores. The "sharp runs in code, split goes to Sonnet" box describes that kind of custom set-up.

- If students ask how to do the same in Claude Code: a **hook** makes fixed, rule-based decisions in code (Lab 6), and the lead model decides the rest.
- Don't ask students to sign up for it: it's a paid third-party API and outside a Pro plan.

## Sticking points

| What happens | What to say |
|---|---|
| The lead skips the reviewer | Prompts are advice. Ask it again. For a hard rule you'd use a hook. |
| The auditor reports the old failure | The fix wasn't committed. Worktrees start from the default branch. |
| A student's machine has `ANTHROPIC_API_KEY` set | Claude Code then bills the API, not Pro. Unset it before the lab. |
| A student hits the Pro usage limit | Pair them with a neighbour for Step 4. `/usage` shows when the limit resets. |
| "Can I see which model each subagent used?" | It's in the subagent file. `Ctrl+O` shows each subagent's full transcript. |

## Assessment

Ask each student to explain, in two sentences, which model they'd give a new subagent that "summarises a 200-line log file" and why. Look for: Haiku (simple reading task), read-only tools, a short summary.

## Facts checked

All Claude Code behaviour in this lesson was checked against [code.claude.com/docs](https://code.claude.com/docs/en/sub-agents) on 20 December 2026: subagent `model`, `effort`, `tools` and `isolation: worktree` fields, `--model`, `--effort`, `opusplan`, Opus 5.5 as the Pro default, and the advisor's retirement date. Re-check the advisor section before each run of the course.
