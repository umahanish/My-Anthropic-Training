# Trainer notes: Lesson 7.9b, one coding agent, two designs

**Slot:** after Lab 9 (spec to pull request), or as a stand-alone session for a group that has seen LangChain. Students need Labs 6 (hooks) and 8 (rules) behind them. **Total:** 90 minutes.

## Before class

1. Run the pre-flight from this folder: `python run_all_checks.py`. Expect every check to pass.
2. Re-read the blog the week you teach. LangSmith's plans, the `mda` commands and the blog's code can change; update the fact-check notes in `README.md` if they do.
3. Decide on the LangChain demo. If you have an Anthropic API key with credit and a LangSmith account, rehearse [`LANGCHAIN_LOCAL_RUN.md`](LANGCHAIN_LOCAL_RUN.md) steps 1 to 5 and show it live (10 minutes). If not, show the blog's file layout and the Studio trace screenshots from your own run.
4. Check each student can run `gh auth status` and `claude` with `/status` showing their Pro account. These two cause most of the lost time.
5. Keep your own LangChain `.env` out of the terminal you teach Claude Code from (see sticking points).

## Timing

| Minutes | What | How |
|---|---|---|
| 0-5 | Section 1 | Show the blog. Ask: "Which of these parts would your company need before it let an agent open pull requests?" |
| 5-15 | Section 2 | Walk the table. Spend the time on `interrupt_on` versus `ask`, and middleware versus hooks |
| 15-20 | Section 3 | The six gaps. Ask which one matters most for a bank or an airline |
| 20-25 | Section 4 | Run `python token_patterns.py` on screen. Let the room spot the `MISSED` rows before you explain |
| 25-85 | Lab | Steps 1 to 4 take longest; circulate there. Steps 5 to 7 mostly wait on Claude |
| 85-90 | Debrief, quiz | Debrief question 1 is the one to keep |

## Key messages

- **The parts map almost one to one.** Instructions, skills, guardrails, approval: a student who understands one design understands the other.
- **Approval is a rule, not a request.** `ask` shows the exact command and waits, like `interrupt_on`. `deny` can't be approved at all. A line in `CLAUDE.md` saying "ask before pushing" is only advice.
- **A guard is only as good as its pattern.** The blog's own example misses the token type GitHub recommends. Test guardrails against real formats.
- **The big difference is where it runs and who it is.** Hosted agent: a sandbox, an auth proxy, many users, service identities. Claude Code: your machine, your credentials, you.

## Sticking points

| Symptom | Cause | Fix |
|---|---|---|
| Claude Code bills an API account, or `/status` shows an API key | `ANTHROPIC_API_KEY` is set, often left over from the LangChain demo | Close the terminal; in a new one check it is `not set` ([Lab 0.2](../Claude_Course_Session7_Student_Lab_Guide_2026_Claude.md#-lab-02-check-your-plan-is-in-charge-5-min)) |
| `gh repo create` fails | `gh` isn't signed in | `gh auth login`, browser login |
| Hooks never fire | Settings edited while Claude Code was running, or the Python name is wrong | Restart `claude`; check `/hooks`; use `py` or `python3` in `"command"` if that is what works in the shell |
| `check_lab.py 4` still fails the fine-grained token | The pattern requires only letters and digits after `github_pat_` | Fine-grained tokens contain `_` too: `[A-Za-z0-9_]` |
| The checker flags an ordinary sentence | The pattern only checks the prefix (`github_pat_` alone) | Require a long run of characters after the prefix |
| Claude asks to push twice | Two pushes (the branch, then a fix after you rejected the PR body) | Expected: each push is approved. The sixth in a session is blocked |
| The feature PR shows the bug fix too | The student started Step 6 before merging the fix and pulling main | Merge the fix PR, `git checkout main`, `git pull`, ask Claude to rebase the feature branch on main |

## Lab answers

**Step 4b:** the course pattern from [section 4 of the lesson](README.md#4-the-token-guardrail-lesson), or anything that catches all five kinds without the false alarms. The reference hook is [`solution/.claude/hooks/token_guard.py`](solution/.claude/hooks/token_guard.py).

**Step 5:** the fix is `weight_kg >= FREE_ALLOWANCE_KG` to `weight_kg > FREE_ALLOWANCE_KG` in `excess_fee`.

**Step 6:** see [`solution/baggage_fees.py`](solution/baggage_fees.py) and [`solution/tests/test_tiers.py`](solution/tests/test_tiers.py). A good answer keeps `tier="standard"` as the default so existing callers don't change, and refuses an unknown tier.

**Debrief 1:** advisory: `CLAUDE.md`'s "Never" list and the skill. Enforced: the `ask` rules (Claude Code waits for you), the `deny` rule (no approval overrides it) and both hooks (exit code 2 blocks the call). Enforced locally only, though: a developer can change their own settings, which is why companies use managed settings and GitHub branch protection.

**Debrief 2:** that it changed only what was asked, that a test covers the reported case, that nothing touches secrets or CI files, and that the body matches the diff.

**Debrief 3:** a shared trigger (Slack or a webhook), a service or per-user identity, a hosted sandbox and server-side guardrails. That is the hosted design. On Claude's side it means the Agent SDK with an API key, or a Team or Enterprise plan, not one person's Pro login.

## Quiz answers

1. `CLAUDE.md` for `instructions.md`; `.claude/skills/add-a-feature/SKILL.md` for the skill (same format).
2. A `permissions.ask` rule on `gh pr create`. `allow` would open the pull request without you seeing it; `deny` would stop it even when you want it, so the agent could never finish.
3. Any two of: fine-grained (`github_pat_`), OAuth (`gho_`), GitHub app user (`ghu_`) or server (`ghs_`) tokens, refresh tokens (`ghr_`), Anthropic keys (`sk-ant-`).
4. The blog's sandbox has an auth proxy, so the agent never holds a token. Claude Code runs on your machine next to your real credentials and files.
5. The hosted design. Slack triggering, per-user identity and an always-on service don't carry over to Claude Code on Pro.

## What the course checks don't run

The pre-flight proves the files, the checker and the hooks offline. It doesn't run:

- Claude Code itself (needs a live Pro sign-in), so the exact wording of Claude's replies in Steps 5 and 6 is what to expect, not a recording.
- `gh repo create`, the real pushes, pull requests and merges (it merges locally instead).
- The optional `pr-roundup.yml` workflow (needs a repository with the `CLAUDE_CODE_OAUTH_TOKEN` secret).
- Anything in `LANGCHAIN_LOCAL_RUN.md` (needs an Anthropic API key; step 6 needs LangSmith Plus), including the fixed `PIIMiddleware` pattern on the LangChain side.

## Fact-check notes (28 December 2026)

| Claim | Source |
|---|---|
| The blog's parts, file names, middleware arguments, GitHub tool list, `interrupt_on`, schedule and memory layers | The blog post, read 28 December 2026 |
| `PIIMiddleware("github_token", detector=r"ghp_[A-Za-z0-9]{36}", strategy="block")` | The blog post |
| Agent Server free with Plus through 31 December 2026; free accounts can upgrade to Plus at no cost | The blog post's own wording, quoted in `LANGCHAIN_LOCAL_RUN.md` |
| Region endpoint, retired model, workspace id, HTTP 403 without LangSmith Deployment | The course author's local run on Windows, 28 December 2026 |
| Permission rules, hooks, skills, `--max-turns`, `/sandbox` | Claude Code documentation; the same features Module 7's Labs 4 to 8 use |
| GitHub token prefixes | GitHub's documentation on token formats |
