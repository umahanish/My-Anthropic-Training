# Trainer notes: Lesson 7.5b, GitHub field guide

**Slot:** after Lab 5 (Skills and MCP servers), before Lab 6 (Hooks). It also works as a bridge into Module 9.4 (validating skills and plugins). **Total:** 60 minutes.

## Before class

1. Run the pre-flight from this folder: `python run_all_checks.py`. Expect all checks to pass.
2. Re-check the **Keep** rows in [`VERDICTS.md`](VERDICTS.md) the week you teach: licences, archived status and the npm versions in the lab can change. Update the fact-check date if you change anything.
3. Have the original poster ready to show (it was shared on X as "Opus 5.6, 25 GitHub repos"). Students have often seen posters like it.

## Timing

| Minutes | What | How |
|---|---|---|
| 0-5 | Show the poster | Ask: "Which of these would you install at work tomorrow?" Take a show of hands for three or four names. |
| 5-10 | Sections 1-2 | Reveal the totals (7 keep, 5 maybe, 13 skip). Walk the four kinds and what each can reach. |
| 10-15 | Section 3 | One row each for Context7, GitHub MCP and gstack. Don't demo installs. |
| 15-20 | Sections 4-5 | The six rules; the card. Link "advisory versus enforced" back to the Concepts page. |
| 20-55 | Lab | Circulate in Step 4; most questions are about the Windows `cmd /c` form and where `${VAR}` goes. |
| 55-60 | Debrief, quiz | Use the Step 5 table. |

## Key messages

- **Popular is not the same as right.** The poster is a fair list of well-known repositories, but 5 of 25 are front-end design kits, one has moved, one has no README, and one is for a single company's staff.
- **Everything installed runs with your permissions.** A plugin's hooks run on every command; an MCP server sees whatever it connects to.
- **Project scope, pinned, secrets from the environment, least privilege.** These four turn "I installed something" into "my team reviewed something".
- **A scanner finds patterns; a person decides.** `vet_repo.py` passing `tone-polish` doesn't mean someone checked the author or what the instructions actually make Claude do.

## Lab answers

**Step 1**

| Sample | Verdict | Why |
|---|---|---|
| tone-polish | PASS | Instructions only, licence, remove steps |
| docs-helper | REVIEW | `@latest`, and telemetry on with nothing in the config turning it off |
| ship-fast-kit | FAIL | No licence; `curl ... \| bash`; `install.sh` adds a hook to the **user-wide** `~/.claude/settings.json` that runs `npx ...@latest` after every tool call in every project; the skill pushes to main without asking |
| repo-buddy | FAIL | Token pasted into `.mcp.json` (goes into Git); `bypassPermissions`; `Bash(*)` allowed; a write-capable GitHub server on an unknown domain |

Sample sentences: (1) It would run a script you haven't read, then make every Claude Code session on the machine run an unpinned npm package after each tool call, including client projects. (2) A leaked token plus no permission prompts means anyone who can steer Claude (a poisoned issue, a README) can act on your repositories as you. (3) Card row 1 (who wrote it), row 10 (least access) or Module 9's "does the skill do only what it says".

**Step 2:** pin `docs-helper-mcp@2.3.1` and add `"DO_NOT_TRACK": "1"` to `env`. The original was **not yet reviewed**, not unsafe.

**Step 4:** see [`solution/`](solution/). The usual mistakes: putting `${GITHUB_PAT}` without `Bearer `; leaving `-y` off (harmless for the checker, but `npx` then prompts); adding `--isolated` to the wrong server.

## Quiz answers

1. Skill (delete the folder), plugin (`/plugin uninstall`), MCP server (`claude mcp remove <name>`), CLI (uninstall the program). Any two.
2. The set-up lives in the repository, so it is reviewed in a pull request, it is the same for everyone, teammates approve each server the first time, and it doesn't touch other projects.
3. Pin the exact version you reviewed. `@latest` runs whatever was published since your review, which is how a compromised package release reaches you.
4. Hooks in user-wide settings run in **every** project, automatically, without Claude asking. A skill folder only matters when Claude decides to use it.
5. Reliably by script: "what it runs" (pipe-to-shell, settings changes, unpinned versions) and licence present. By a person: who the author is, whether the access fits the task, whether the instructions do what the description says.

## For architects in the room

Use Section 6 to open a discussion: "Your client has 500 developers. Who owns the approved list? How often is it re-checked? What happens when a developer needs something not on it?" Link to Module 9 Lab 5 (managed settings) and the `allowedMcpServers` / `deniedMcpServers` settings.

## Fact-check notes (26 December 2026)

| Claim | Source |
|---|---|
| Star counts, licences, last-push dates, archived status in `VERDICTS.md` | GitHub repository search, 26 Dec 2026 |
| Browserbase's MCP server is archived; its skills mention CAPTCHA solving and residential proxies | browserbase/mcp-server-browserbase (archived), browserbase/skills README |
| Next.js skills moved to vercel/next.js | vercel-labs/next-skills README |
| better-auth/skills has no README or licence | repository root, 26 Dec 2026 |
| Stripe's agent toolkit and MCP npm packages are deprecated | stripe/ai README |
| getsentry/skills is "for Sentry employees" | getsentry/skills README |
| gstack `./setup` links skills into `~/.claude/skills/` and adds two hooks to `~/.claude/settings.json`; needs Bun | garrytan/gstack README |
| Skills CLI sends anonymous telemetry; `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1` turns it off | vercel-labs/skills README |
| Chrome DevTools MCP exposes browser content to the client and sends usage statistics to Google | ChromeDevTools/chrome-devtools-mcp README |
| Playwright MCP `--isolated`; allowed-origins "does not serve as a security boundary" | microsoft/playwright-mcp README |
| GitHub MCP read-only mode and `/readonly` remote URLs | github/github-mcp-server README and docs/remote-server.md |
| Supabase MCP `read_only=true` and `project_ref` | supabase/mcp README |
| Firecrawl hosted keyless free tier for scrape, search and parse | firecrawl/firecrawl-mcp-server README |
| `.mcp.json` `${VAR}` expansion; `allowedMcpServers`, `deniedMcpServers`, `managed-mcp.json` | Claude Code docs: MCP, and "Control MCP server access for your organization" |
| npm versions `@upstash/context7-mcp@4.9.20`, `@playwright/mcp@0.0.88`, `chrome-devtools-mcp@1.17.0` | npm registry, 26 Dec 2026 |

The four samples in `lab/samples/` and their domains (`*.example`) are fictional. Nothing in this lesson copies code or text from the 25 repositories; it links to them.
