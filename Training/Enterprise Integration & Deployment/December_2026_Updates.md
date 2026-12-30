# Module 9: what changed after 19 December 2026

The rest of this module was checked on 19 December 2026. This page adds what happened in the week
after, with the topic each item belongs to. Every item fits inside the existing 5-hour plan: read it
in the slot named below (2 to 5 minutes each). Checked on **28 December 2026**.

| Item | Topic | Where it goes in the day | Minutes |
|---|---|---|---|
| [1. Opus 5.6 and Sonnet 5.6](#1-new-models-claude-opus-56-and-sonnet-56-21-december) | 9.1, 9.5 | After Workshop 9.1, before Lab P1 | 3 |
| [2. Fake skills on skills.sh](#2-real-case-about-10000-fake-skills-on-skillssh-21-to-23-december) | 9.4 | Debrief of Workshop 9.4 | 5 |
| [3. Two MCP server advisories](#3-real-case-mcp-servers-arent-scanned-two-december-advisories) | 9.4 | Same debrief, after item 2 | 3 |
| [4. Saved logins on personal plans](#4-new-on-personal-plans-saved-logins-for-browser-tasks-18-december-beta) | 9.5 | Discussion at the end of Lab P5 | 3 |

---

## 1. New models: Claude Opus 5.6 and Sonnet 5.6 (21 December)

**What happened.** Anthropic released Claude Opus 5.6 and Claude Sonnet 5.6 on 21 December 2026.
They improve on the 5.5 models in coding and professional work, at the **same API prices** as the
5.5 models. Both are in the Claude apps and Claude Code on paid plans, so **Pro students will see
them in the model picker**. Sonnet 5.6 is also on the Free plan.

| Model | API ID | Input / output, $ per million tokens |
|---|---|---|
| Claude Opus 5.6 | `claude-opus-5-6` | $4 / $20 (same as Opus 5.5) |
| Claude Sonnet 5.6 | `claude-sonnet-5-6` | $2 / $10 (same as Sonnet 5.5) |

**What changes in this module**

- **Lab P1:** use whatever the picker shows. If it offers Opus 5.6 and Sonnet 5.6, use those. The
  lesson is the same: lower the effort before you switch to a smaller model.
- **Thinking can't be turned off on the 5.6 models.** Anthropic's release note says "Thinking is now
  always on in Sonnet 5.6". In the API, Opus 5.6 and Sonnet 5.6 reject a request that tries to turn
  thinking off; **effort** is the control, and its default is `medium`. That's the 9.1 rule in one
  line: you tune effort, not on/off.
- **Lab 1 still uses the 5.5 models,** because its benchmark was run on them. That is the last box in
  the model-choice flowchart, "re-test when a new model ships", happening for real: a company that
  picked Sonnet 5.5 for a route on 19 December should re-run its test set on Sonnet 5.6 before
  switching. Same price doesn't mean same accuracy on your task.
- **Two API behaviours to tell engineers about** (from the release note): "structured outputs no
  longer guarantee a schema match and thinking summaries no longer stream". Code that trusted the
  JSON shape needs to check it again. Module 10 picks this up.

**Governance angle (9.5).** On **Enterprise**, the new models are **off by default**. An Owner turns
them on in **Organization settings > Models**. The release note also says that on **5 January
2027**, Enterprise access and defaults update based on current settings unless an Owner opts out
first. That's a real example of the Models tab in a custom role: someone has to decide, and there's
a date.

**Ask the room:** you are the Owner. Do you turn Opus 5.6 on for everyone on day one, for a pilot
group, or wait until 5 January? What would you check first?

Source: [Claude changelog, "Claude Opus 5.6 and Claude Sonnet 5.6"](https://claude.com/changelog/claude-opus-5-6-and-sonnet-5-6), 21 December 2026.

---

## 2. Real case: about 10,000 fake skills on skills.sh (21 to 23 December)

**What happened.** JFrog's researchers reported fake agent skills on skills.sh, a public skills
directory. Their first count was 4,980; by 23 December it was about 10,000, hosted on surge.sh
sites and in hundreds of new GitHub repositories. JFrog confirmed malicious code in 4,628 of the
GitHub skills.

**How the attack worked**

- "Each skill tells the agent to run a bundled script, without asking the user." On Windows the
  script downloaded an information stealer (saved browser passwords and cookies, crypto wallets,
  clipboard, screenshots).
- **Borrowed names and big numbers:** one fake used the name of a well-known vendor's skill and
  showed over 200,000 installs. JFrog said it couldn't prove the counts were fake, because it can't
  see the directory's data. Install counts aren't evidence of safety.
- **Clean first, malicious later:** one account published 17 clean skills, then added malicious code
  about two hours later.
- **Scanners missed most of them**, and "a malicious rating changed nothing visible: the skills were
  still listed and ranked."
- "Removing a skill from the directory does not remove it from your computer."

**Map it to Handout 9.4.** The checklist already catches this skill: it runs a script, the script
reaches an unknown site, and the source isn't trusted. Two lines were added to the checklist
because of this case: "it doesn't tell the agent to run anything without asking me", and "I pinned
the exact version I reviewed, and I'll review again when it changes".

**Why it matters on Pro.** Enterprise has built-in scanning; Pro doesn't (Lab P4). This case shows
that even scanning isn't enough, and that the review has to happen again on every new version.
Lesson 7.5b's [vetting card](../Claude-code/GitHub-Field-Guide/VETTING_CARD.md) has the same
checks for repositories.

Source: [The Next Web, "JFrog finds 4,980 fake AI agent skills…"](https://thenextweb.com/news/fake-ai-agent-skills-skills-sh-jfrog-windows-infostealer), published 21 December, updated 23 December 2026.

---

## 3. Real case: MCP servers aren't scanned (two December advisories)

Concepts §5 says Enterprise skill scanning **doesn't cover MCP servers**. Two advisories from
December show why that gap matters. Neither was a skill: both were MCP servers people install
themselves.

| Server | What went wrong | Fix |
|---|---|---|
| `mcp-server-git` (the reference Git server) | When `git` failed against a remote with credentials in its URL, the error message could include the token, and the agent passed that error back to the model | Upgrade to `mcp-server-git` 2026.12.25 (MCP Servers v2.10.0), advisory GHSA-wmqp-mjqx-wrvr. It needs Python 3.11 or later; on 3.10, pip can quietly install an older release without the fix |
| `mcp-memory-service` | Several advisories, including document endpoints with no authentication that let anyone who can reach the server read, write and delete memories (CVE-2026-50027, rated 9.8), and a health endpoint open to the whole network because the default address is 0.0.0.0 (CVE-2026-29787) | Upgrade, and never expose a memory server beyond localhost without authentication |

**The 9.4 lesson:** a review covers everything that gets access, not just skills. For an MCP server,
ask who wrote it, which version you pinned, which network address it listens on, and what it puts
in its error messages.

Sources: [Developers Digest, "MCP Servers v2.10.0: Git Credential Fix"](https://www.developersdigest.tech/blog/mcp-servers-2-10-0-git-credential-fix-filesystem-node-permissions-2026); [GitLab advisory database, mcp-memory-service](https://advisories.gitlab.com/pkg/pypi/mcp-memory-service). Checked 28 December 2026.

---

## 4. New on personal plans: saved logins for browser tasks (18 December, beta)

**What happened.** Anthropic added **saved logins** for Claude's browser tasks, in beta, for **Pro,
Max and Ultra in the US**, rolling out gradually. When Claude signs in to a site for you, you can
choose "Save for next time".

- By default, **you approve each later sign-in**. You can set a login to **"Always allow"**, so
  Claude signs in without asking in most cases.
- "Password fields are hidden from Claude." Saved passwords are locked with your passkey by default.
- With **"Always allow"**, Anthropic holds the encryption key and can open the password.
- Many banks and single sign-on providers can't be saved.

**Why it's in 9.5.** The release note lists it for individual accounts and doesn't mention Team or
Enterprise. So it's a good test of the Lab P5 question: **should a work password ever be saved in a
personal account?** In a company, sign-in to work systems goes through SSO, and leavers lose access
when IT turns their account off. A work password saved in a personal account doesn't follow that rule.

**Ask the room:** which is safer for a work system: "approve each sign-in" or "Always allow"? And
which of the three Team or Enterprise controls from Lab P5 would replace this altogether?

Source: [Claude changelog, "Saved logins for browser tasks"](https://claude.com/changelog/saved-logins-for-browser-tasks), 18 December 2026.

---

## Looked at, and left out

- **Agent identity for Claude Tag** (admins give Claude its own accounts per channel, and revoking
  the identity ends its access everywhere). Interesting for governance, but it was announced in June
  2026, isn't on Pro, and Module 9 already has more than five hours.
- **METR's review of Anthropic's agent monitoring** (22 December). It's about monitoring, so it's in
  Module 10's update page (`December_2026_Updates.md` in the Observability, Guardrails folder).
