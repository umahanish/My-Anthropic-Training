# Capstone: set up Claude Code for your own team's repository
### Module 7, Part D (60 to 90 minutes, in pairs)

**Brief:** take a repository you work on (or a copy of one, or any open-source project you know) and set it up so that a new colleague could start Claude Code there tomorrow and get good, safe results. Then prove one enforced control works and demo Claude doing one real task.

**Use a copy or a branch.** No real secrets, customer data or production credentials in what you commit. If you can't use work code in class, use [`../lab-repo`](../lab-repo/) or the course's [`Python-Labs-2026`](../../Python-Labs-2026/).

```mermaid
flowchart LR
    A["1. Learn the repo<br/>plan mode"] --> B["2. CLAUDE.md<br/>+ one rule"]
    B --> C["3. One skill<br/>+ one subagent"]
    C --> D["4. One hook<br/>+ deny rules"]
    D --> E["5. Prove it<br/>check_capstone.py"]
    E --> F["6. Demo a real task"]
```

## Steps

1. **Learn the repo (10 min).** In plan mode, ask Claude: *"Explain how this project is built, tested and deployed. What would surprise a new developer?"* Note what it gets wrong: that's what CLAUDE.md must say.
2. **Memory (15 min).** `/init`, then cut and correct. Keep CLAUDE.md under 200 lines: build and test commands, layout, conventions that differ from the defaults, and what never to touch. Move file-specific guidance to one `.claude/rules/` file with `paths:`.
3. **Capabilities (20 min).** Add one skill your team would use weekly (a release checklist, a runbook, "add a new API endpoint the way we do it") and one read-only subagent (reviewer, test-gap finder, log analyst).
4. **Enforcement (15 min).** Add at least one hook that blocks something risky for *your* repo (editing generated files, migrations, secrets files, the CI config) and `permissions.deny` rules (for example `Bash(git push *)`, `Read(./.env)`). Test the hook by piping a fake event into it, as in Lab 6.1, for one path it must block and one it must allow, including a Windows-style path.
5. **Prove it (5 min).** Write `CAPSTONE.md` in the repo: what you added and why, the hook test commands with their output, and one thing you'd still not trust Claude with. Then run:
   ```bash
   python check_capstone.py /path/to/your/repo
   ```
   **Expected:** `5/5 must-haves in place`.
6. **Demo (5 min per pair).** Show Claude doing one real task in your repo using your setup (ideally your skill or subagent), and show your hook stopping a bad edit.

## Worked example

The [`../solution/`](../solution/) folder is a complete setup for the lab project: `CLAUDE.md`, a path-scoped testing rule, the `contract-review` and `fix-bug` skills, a read-only `code-reviewer` subagent, and a `settings.json` with a test-protection hook and two deny rules. Copy the shape, not the content: your repo's risks are different.

## Rubric (20 points)

| Area | 0 | 2 | 4 |
|---|---|---|---|
| **CLAUDE.md and rules** | Missing, or a long generic `/init` dump | Correct but generic | Short, specific to the repo, says what Claude got wrong in step 1; one path-scoped rule |
| **Skill** | None | Exists but vague, or never triggers | A procedure the team really repeats, with a description that says *when*, and it works in the demo |
| **Subagent** | None | Exists, full tool access | Focused job, read-only tools, clear `description` |
| **Enforcement** | None | Hook or deny rules, untested | Hook and deny rules, tested with a block and an allow case (including a Windows path), results in `CAPSTONE.md` |
| **Judgement** | Can't explain choices | Explains what was added | Explains advisory versus enforced for their repo, names what still needs server-side control (branch protection, CI, secrets scanning) |

A score of **14 or more** is a pass.

**Discussion for the demo:** you shared `.claude/settings.json` and `.mcp.json` with your whole team through Git. Who should review changes to those files, and why? (They run code and grant tools on every developer's machine.)
