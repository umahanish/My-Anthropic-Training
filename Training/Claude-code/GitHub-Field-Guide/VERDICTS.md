# The 25 poster repos: what each one really is, and our verdict

**Checked on 26 December 2026** against each repository's own GitHub page and README. Stars, licences and activity change, so check again before you teach from this page.

The poster ("Opus 5.6, 25 GitHub repos", shared on X) names products and people, not repositories. The first column is the poster's name; the second is the repository we matched it to.

**Verdicts**

- **Keep:** worth teaching in this course, and worth knowing as an architect.
- **Maybe:** useful in a narrower case (named in the reason). Mention it, don't build a lab on it.
- **Skip:** good at what it does, but outside this course, or there is a better or safer choice.

**Kind:** *Skill* = instructions (and sometimes scripts) Claude loads when relevant. *Plugin* = a bundle of skills, commands, agents, hooks or MCP servers installed with `/plugin`. *MCP* = a server that gives Claude new tools. *CLI* = a command-line program Claude runs with Bash.

## 01 Research

| Poster | Repository | Kind | Licence | Stars (k) | Verdict | Why |
|---|---|---|---|---|---|---|
| Firecrawl | [firecrawl/firecrawl-mcp-server](https://github.com/firecrawl/firecrawl-mcp-server) (engine: [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl)) | MCP | MIT (engine AGPL-3.0) | 8 (engine 224) | Maybe | Turns web pages into clean text for RAG and research agents. Hosted service: scrape and search have a rate-limited keyless free tier, the rest needs an API key and credits. Note the AGPL licence before you self-host the engine inside a company. |
| Browserbase | [browserbase/skills](https://github.com/browserbase/skills) (the MCP server [browserbase/mcp-server-browserbase](https://github.com/browserbase/mcp-server-browserbase) is archived) | Plugin | none listed | 4 | Skip | Paid cloud browsers. Its skills advertise CAPTCHA solving and residential proxies, which most company policies and many sites' terms don't allow. Playwright MCP covers the course need. |
| Matt Pocock | [mattpocock/skills](https://github.com/mattpocock/skills) | Plugin / skills | MIT | 358 | **Keep** | Small engineering skills: `/to-spec`, `/tdd`, `/grill-me`, `/triage`, `/diagnosing-bugs`. They match Lab 2 (explore, plan, code) and Lab 9 (spec to TDD to pull request). Plain instructions, easy to read before you install. |
| Excalidraw | [excalidraw/excalidraw-mcp](https://github.com/excalidraw/excalidraw-mcp) | MCP (MCP App) | none listed | 6 | Maybe | Draws hand-drawn architecture diagrams you can edit. Useful for architects; the official remote server works as a custom connector. No licence file and no commits since March 2026, so treat it as a demo, not a dependency. |
| Context7 | [upstash/context7](https://github.com/upstash/context7) | MCP + CLI + skill | MIT | 67 | **Keep** | Gives Claude current library docs instead of what it remembers. Teaches the "stale knowledge" problem in one demo. Free API key for higher rate limits. |

## 02 Design

| Poster | Repository | Kind | Licence | Stars (k) | Verdict | Why |
|---|---|---|---|---|---|---|
| UI UX Pro Max | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Plugin / skill | MIT | 172 | Skip | Design-system advice for front-end work. Its search script is standard-library Python with no network calls, which makes it a good *reading* example for Module 9, but the topic is outside this course. |
| Impeccable | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Skills + CLI | Apache-2.0 | 131 | Skip | UI polish and critique commands. Front-end only; its CLI sends usage data unless you turn it off. |
| Emil Kowalski | [emilkowalski/skills](https://github.com/emilkowalski/skills) | Plugin / skills | MIT | 68 | Skip | Animation and interface judgement from a well-known UI engineer. Great for front-end teams, not for this course. |
| Vercel Skills | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | Skills | none listed | 36 | Skip | React, Next.js and Vercel cost reviews. No licence file. Front-end and Vercel-specific. |
| HyperFrames | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Skills + CLI | Apache-2.0 | 114 | Maybe | Renders HTML and animation to MP4 from Claude Code. Useful for making course videos and demo clips, not as course content. |

## 03 Build

| Poster | Repository | Kind | Licence | Stars (k) | Verdict | Why |
|---|---|---|---|---|---|---|
| Next.js Skills | [vercel-labs/next-skills](https://github.com/vercel-labs/next-skills) (moved into [vercel/next.js](https://github.com/vercel/next.js)) | Skills | none listed | 1 | Skip | The repository now only says "moved". A good lesson in itself: posters go stale fast. |
| Supabase | [supabase/mcp](https://github.com/supabase/mcp) and [supabase/agent-skills](https://github.com/supabase/agent-skills) | MCP + skills | Apache-2.0 / MIT | 3 / 3 | Maybe | Use its security page as reading: an MCP server with database access is exposed to prompt injection, so connect read-only (`read_only=true`) and to one project (`project_ref`). Only for teams on Supabase. |
| Better Auth | [better-auth/skills](https://github.com/better-auth/skills) | Skills | none listed | 0.2 | Skip | No README and no licence at the time of checking. Fails the vetting card before you open a file. |
| Stripe AI | [stripe/ai](https://github.com/stripe/ai) | Plugin | MIT | 2 | Skip | Several of its packages are now deprecated in favour of Stripe's hosted MCP server. Payments only; never give an agent live payment keys in a training lab. |
| Cloudflare | [cloudflare/skills](https://github.com/cloudflare/skills) (MCP: [cloudflare/mcp-server-cloudflare](https://github.com/cloudflare/mcp-server-cloudflare)) | Plugin | Apache-2.0 | 4 | Skip | Official and well kept, but only for Cloudflare. Our labs use AWS, Azure and GCP. |

## 04 Launch

| Poster | Repository | Kind | Licence | Stars (k) | Verdict | Why |
|---|---|---|---|---|---|---|
| Humanizer | [blader/humanizer](https://github.com/blader/humanizer) | Skill | MIT | 85 | Maybe | Rewrites AI-sounding prose. One `SKILL.md`, no scripts: the cleanest example of a low-risk skill to contrast with gstack in the vetting lab. |
| Baoyu Skills | [JimLiu/baoyu-skills](https://github.com/JimLiu/baoyu-skills) | Plugin / skills | MIT | 29 | Skip | 20+ content and graphics skills, many aimed at Chinese social platforms. Needs Bun; the author warns that installing all of them wastes context. |
| Resend | [resend/resend-skills](https://github.com/resend/resend-skills) (MCP: [resend/resend-mcp](https://github.com/resend/resend-mcp)) | Plugin + MCP | MIT | 0.2 / 0.6 | Skip | Sending email from an agent. Official but narrow; an agent that sends mail needs the approval steps from Module 9 first. |
| Agent Browser | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | CLI + skill | Apache-2.0 | 57 | Skip | A capable browser CLI, but it does the same job as Playwright, which the course already uses. |
| GitHub MCP | [github/github-mcp-server](https://github.com/github/github-mcp-server) | MCP | MIT | 36 | **Keep** | GitHub's official server: issues, pull requests, Actions, code scanning. Has a read-only mode and toolsets, which make it the best example of least privilege in the course. Links to Lab 6.3. |

## 05 Test

| Poster | Repository | Kind | Licence | Stars (k) | Verdict | Why |
|---|---|---|---|---|---|---|
| gstack | [garrytan/gstack](https://github.com/garrytan/gstack) | Skills + hooks | MIT | 146 | **Keep** (as a case study) | Review, QA and pull-request commands from Y Combinator's CEO. Its `./setup` script adds two hooks to your user-wide `~/.claude/settings.json` and needs Bun. Exactly the kind of install students should read before running. |
| Playwright | [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | MCP | Apache-2.0 | 41 | **Keep** | Microsoft's browser automation for agents, using accessibility snapshots instead of screenshots. Its own README says the Playwright CLI with skills uses fewer tokens for coding agents: a good discussion point. |
| DevTools MCP | [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | MCP (also a plugin) | BSD-3-Clause | 65 | **Keep** | Google's Chrome DevTools for agents: performance traces, network and console. Its disclaimer says the agent can read anything in that browser, and it sends usage statistics to Google. Use a separate test profile. |
| Sentry Skills | [getsentry/skills](https://github.com/getsentry/skills) | Plugin | Apache-2.0 | 1 | Skip | The README says these are skills *for Sentry employees*. The debugging skills the poster means are in [getsentry/sentry-for-ai](https://github.com/getsentry/sentry-for-ai). |
| Skills CLI | [vercel-labs/skills](https://github.com/vercel-labs/skills) | CLI | MIT | 45 | **Keep** | `npx skills add owner/repo` installs skills into Claude Code and 70+ other agents. Students will meet it everywhere, so teach it with the vetting card. It sends anonymous telemetry unless you set `DISABLE_TELEMETRY=1`. |

## Totals

| Verdict | Count | Repos |
|---|---|---|
| Keep | 7 | Context7, Matt Pocock skills, GitHub MCP, gstack (case study), Playwright MCP, Chrome DevTools MCP, Skills CLI |
| Maybe | 5 | Firecrawl, Excalidraw, HyperFrames, Supabase, Humanizer |
| Skip | 13 | Browserbase, UI UX Pro Max, Impeccable, Emil Kowalski, Vercel Skills, Next.js Skills, Better Auth, Stripe AI, Cloudflare, Baoyu Skills, Resend, Agent Browser, Sentry Skills |

The poster is a fair list of *popular* repositories. Popular is not the same as right for your team: 5 of the 25 are front-end or design tools, 1 has moved, 1 has no README, 1 is meant for one company's own staff, and 1 product's MCP server is archived.
