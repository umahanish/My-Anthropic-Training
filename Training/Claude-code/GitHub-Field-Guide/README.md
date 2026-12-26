# Lesson 7.5b: GitHub field guide (choosing and vetting community skills, plugins and MCP servers)

**Module 7, extends topic 7.5 Skills & MCP Server Integration, and links to Module 9.4 (validating skills and plugins)** · 60 minutes (20 min lesson, 40 min lab) · Works on a **Pro** plan · Lab is fully offline

> **You'll learn to:** tell what a "must-have GitHub repo for Claude Code" really is, decide whether your team should use it, and install the ones you keep with the least access they need.
> **You'll build:** a vetting verdict for four sample repositories, a vetting card for one real repository, and a safe project set-up (`.mcp.json` plus deny rules) for three trusted MCP servers, checked by a script.

| Part | File | Time |
|---|---|---|
| Lesson (this page) | `README.md` | 20 min |
| All 25 poster repos, checked one by one | [`VERDICTS.md`](VERDICTS.md) | reference |
| Vetting card (print one per repo) | [`VETTING_CARD.md`](VETTING_CARD.md) | 5 min per repo |
| Lab | [`LAB.md`](LAB.md) | 40 min |
| Reference answer | [`solution/`](solution/) | for checking your work |
| Checkers | `python vet_repo.py lab/samples/<name>` and `python check_config.py --path ~/field-guide-lab` | 1 min |
| Trainer notes | [`TRAINER_NOTES.md`](TRAINER_NOTES.md) | for the trainer |

---

## 1. Why this matters

Posters and threads like "25 GitHub repos that make Claude Code 10x better" get shared every week. The one this lesson started from lists 25 names in five groups: research, design, build, launch and test. We checked every one (see [`VERDICTS.md`](VERDICTS.md)):

- **7 are worth teaching.** They help any developer or architect who uses Claude Code.
- **5 are useful in a narrower case.**
- **13 are good tools that don't belong in this course:** front-end design kits, one cloud vendor's skills, a repository that has moved, one with no README, and one written for a single company's own staff.

The bigger lesson is not the list. **Anything you install into Claude Code runs with your permissions.** A skill can tell Claude what to do with your files. A plugin can add hooks that run on every command. An MCP server can read your browser, your repositories or your database. Popularity on GitHub tells you a repository is well known, not that it is right, or safe, for your team.

## 2. What kind of thing is it?

The first question for any repository is what it adds to Claude Code, because that decides what it can reach.

| Kind | What it adds | Where it lives | What it can reach | How to remove it |
|---|---|---|---|---|
| **Skill** | Instructions (and sometimes scripts) Claude loads when relevant | `.claude/skills/` (project) or `~/.claude/skills/` (you) | Whatever tools Claude already has, plus its own scripts if Claude runs them | Delete the folder |
| **Plugin** | A bundle: skills, commands, agents, **hooks**, MCP servers | Installed with `/plugin install` from a marketplace | Everything in the bundle. Hooks run without asking Claude | `/plugin uninstall` |
| **MCP server** | New tools (and sometimes a remote service) | `.mcp.json` (project) or your user config | What the server connects to: browser, GitHub, a database, a web API | `claude mcp remove <name>` |
| **CLI** | A program Claude runs with Bash | Your machine (`npm i -g`, `brew`) | Whatever your user account can do | Uninstall the program |

Four of the poster's "repos" are not repositories at all but people or products (Matt Pocock, Vercel Skills, Stripe AI, Cloudflare). Matching a name to the right, official repository is the first vetting step.

## 3. The seven worth knowing

Arranged by where they fit in the Explore, Plan, Code, Commit workflow from Lab 2:

![Where the seven repos fit in the Claude Code workflow](images/field-guide-map.svg)

```mermaid
flowchart LR
    P["Plan<br/>Matt Pocock skills<br/>/to-spec, /grill-me"] --> D["Look up docs<br/>Context7"]
    D --> C["Code and test<br/>Playwright MCP<br/>Chrome DevTools MCP"]
    C --> R["Review<br/>gstack (case study)<br/>/review"]
    R --> S["Ship<br/>GitHub MCP<br/>read-only first"]
    I["Install any of them<br/>Skills CLI + vetting card"] -.-> P
    I -.-> C
    I -.-> R
```

| Repo | What it is | Use it when | Install it safely | Watch out for |
|---|---|---|---|---|
| [mattpocock/skills](https://github.com/mattpocock/skills) | Short engineering skills: `/to-spec`, `/tdd`, `/grill-me`, `/triage`, `/diagnosing-bugs` | Turning a vague request into a spec, then working test first (Lab 9) | Read the `SKILL.md` of the two or three you want and copy only those into `.claude/skills/` | It is one person's way of working; adapt it to your team's rules |
| [upstash/context7](https://github.com/upstash/context7) | An MCP server and CLI that fetch current library docs | Claude suggests an API that no longer exists, or the library is newer than the model | Project `.mcp.json`, pinned npm version, API key from an environment variable | Your search terms go to Upstash's service; don't send client code names |
| [github/github-mcp-server](https://github.com/github/github-mcp-server) | GitHub's official MCP server | Reading issues, pull requests and Actions logs from Claude Code | Start with the **read-only** remote URL and a fine-grained token scoped to one repository | A token with write access lets Claude push, merge and comment as you |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | Browser automation through accessibility snapshots | Testing a web page or reproducing a UI bug | Pinned version and `--isolated` (no saved profile on disk) | Its allowed-origins option "does not serve as a security boundary" (its own words). Never point it at your signed-in browser |
| [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Chrome DevTools for agents: performance traces, network, console | Finding why a page is slow, or what failed in the network tab | Pinned version, `--isolated`, a test profile | The agent can read everything in that browser; it sends usage statistics to Google unless turned off |
| [garrytan/gstack](https://github.com/garrytan/gstack) | Review, QA and pull-request commands with a destructive-command guard | As a **case study**: read how its review works before you write your own | Read `./setup` first: it links skills into `~/.claude/skills/` and adds two hooks to `~/.claude/settings.json`. Try it in a throwaway user account or container, not your work machine | User-wide hooks affect every project you open, including client work |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | The `npx skills add owner/repo` installer for 70+ agents | You'll see it in almost every skills README | Add `--skill <name>` to take one skill, not the whole repository; set `DISABLE_TELEMETRY=1` | It installs whatever is in the repository at that moment, so read first, install second |

## 4. Six rules for installing safely

1. **Read before you run.** Open every `SKILL.md`, script, hook and `setup` file. If you can't read it in 10 minutes, it is too big to install without a review.
2. **Project scope first.** `claude mcp add --scope project ...` writes `.mcp.json` into the repository, so the set-up is reviewed in a pull request like any other change, and teammates approve each server when they first open the project. User-wide installs (`~/.claude/`) touch every project, including client work.
3. **Pin the version.** `npx -y @playwright/mcp@latest` runs whatever was published this morning. Pin the version you reviewed (`@playwright/mcp@0.0.88`) and update on purpose.
4. **Secrets come from the environment.** `.mcp.json` supports `${VAR}`, so write `"Bearer ${GITHUB_PAT}"`, never the token itself. The file goes into Git.
5. **Least privilege.** Read-only modes, narrow toolsets, a token for one repository, an isolated browser profile. Add `permissions.deny` rules in `.claude/settings.json` for the tools you never want used (Lab 8 showed how).
6. **Know how to leave.** Before installing, write down the remove command and what the install changed. If you can't say how to undo it, don't install it.

> **Advisory versus enforced** (from the Concepts page): a skill that *says* "never push to main" is advice. A deny rule on the push tool, or a read-only token, is enforcement. Rules 4 and 5 are about enforcement.

## 5. The vetting card

Module 9's [skill review checklist](../../Enterprise%20Integration%20%26%20Deployment/Workshop_Handouts.md#handout-94-skill-review-checklist) asks what a single skill does. A GitHub repository adds questions about the people and the install. [`VETTING_CARD.md`](VETTING_CARD.md) combines both:

| Area | Question | Red flag |
|---|---|---|
| Who | Is this the official repository for the product, or a person you can identify? | A look-alike name, a fork, no owner you can trace |
| Licence | Is there a licence file, and does it fit company use? | No licence (you have no right to reuse it), or AGPL for something you'll host |
| Activity | Was it changed recently? Is it archived or moved? | Archived, "moved", no commits for months on a fast-moving topic |
| What it runs | Does install run a script, add hooks or write outside the project? | `curl ... \| sh`, `./setup` that edits `~/.claude/settings.json`, `@latest` everywhere |
| What it reaches | Which tokens, browsers, databases or web services does it touch? | Asks for write tokens or full access when the task needs read |
| Data leaving | Does it send telemetry or your content to a service? Can you turn it off? | Telemetry you can't disable, or an unknown endpoint |
| The skill itself | Module 9 handout 9.4, one row per skill | Any 9.4 red flag |

The lab gives you `vet_repo.py`, a small offline scanner that finds the automatable red flags. The rest needs a person, which is the point of the Module 9 discussion question "which checks could a program do?".

## 6. For architects: what to take to a client

Individual developers ask "which repos should I install?". A client's architecture board asks a different question: **"how do we let 500 developers use community tools without 500 different set-ups?"** The answer you can bring:

- **An approved list,** reviewed with the vetting card, owned by a named team, re-checked each quarter.
- **Project-scoped `.mcp.json` and `.claude/settings.json` in a template repository,** so new projects start safe.
- **Managed settings** (Module 9, Lab 5): `allowedMcpServers` and `deniedMcpServers` restrict which MCP servers can run, and a `managed-mcp.json` can provide a fixed set to everyone.
- **An internal plugin marketplace** that mirrors the approved, pinned versions, instead of each developer adding public marketplaces.

That is the same supply-chain thinking you already apply to npm and PyPI packages, applied to agent tools. Being able to explain it is a real differentiator for an AI architect.

## 7. Quick quiz

1. Name two of the four kinds of thing a "Claude Code repo" can add, and how you remove each.
2. Why is `--scope project` safer than a user-wide install for a team?
3. A README says `npx -y some-mcp@latest`. What do you change before adding it to `.mcp.json`, and why?
4. gstack's `./setup` adds hooks to `~/.claude/settings.json`. Why does that matter more than a skill folder?
5. Which two rows of the vetting card can a script check reliably, and which need a person?

Answers are in [`TRAINER_NOTES.md`](TRAINER_NOTES.md#quiz-answers).

## Fact-check notes

Checked against each repository's README and GitHub metadata on **26 December 2026**. Tool versions in the lab (`@upstash/context7-mcp@4.9.20`, `@playwright/mcp@0.0.88`, `chrome-devtools-mcp@1.17.0`) were the latest on npm that day; newer ones will exist by the time you teach. The `.mcp.json` `${VAR}` expansion and the `allowedMcpServers` / `deniedMcpServers` settings are from the Claude Code documentation pages on MCP and managed MCP.
