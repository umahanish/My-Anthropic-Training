# Enterprise Integration & Deployment: Student Guide
### Module 9, Part C: workshops, case studies and live labs

This part is about organizational decisions: which model to use, how real companies rolled Claude
out, and how to govern access safely at scale. Each workshop now has a matching offline lab in
[`labs/`](labs/README.md), so the decision you discuss is one you can also test. Read
[Part A](00_Start_Here_Enterprise_Concepts.md) first if you haven't.

Product facts here were checked against Anthropic's help center and docs on 19 December 2026.
Admin consoles change often: check the linked help pages before you teach a live session.

**On a Pro plan?** Most screens in this module belong to Team and Enterprise plans. Each section
below has a 🟣 **Pro path**: a hands-on version you can do with your own Pro account, from
[`Pro_Plan_Labs.md`](Pro_Plan_Labs.md). Printable tables for every workshop are in
[`Workshop_Handouts.md`](Workshop_Handouts.md).

**Legend:** 🟢 Workshop (group exercise) · 📖 Case study (read and discuss) · 🔵 Lab (offline, in Python) · 🟣 Pro path (in claude.ai)

| Topic | Section | Workshop or case study | Hands-on |
|---|---|---|---|
| 9.1 Choosing the right model | [9.1](#91-choosing-the-right-claude-model-for-the-task-workshop) | Assign the right model | Pro Lab P1, Lab 1 |
| 9.2 Use cases by role | [9.2](#92-claude-in-action-use-cases-by-role-case-studies) | Three case studies, role canvas | Pro Lab P2 |
| 9.3 Enterprise search | [9.3](#93-enterprise-search-and-knowledge-management-lab) | Who can find what | Pro Lab P3, Lab 3 |
| 9.4 Safety and validating skills | [9.4](#94-safety-best-practices-and-validating-skills-and-plugins-workshop) | Review before you install | Pro Lab P4, Lab 4 |
| 9.5 Sharing, roles and governance | [9.5](#95-team-sharing-role-based-access-and-governance-workshop) | Design the pilot | Pro Lab P5, Lab 2 |

---

## 9.1 Choosing the right Claude model for the task: workshop

![Choosing a model for an API task](images/model_choice_ladder.svg)

**Two different questions, two different answers:**

- **In the Claude apps and Claude Code**, people pick a model for their own work. Anthropic's current
  advice: start with **Opus** for most coding and knowledge work. If you want it faster or cheaper,
  **lower the effort first**, before you switch to a smaller model. Use **Sonnet** for bounded,
  well-defined tasks, and **Haiku** for quick, simple ones. Treat **Fable** as an escalation for the
  hardest, longest problems. Admins can limit models and cap effort per custom role.
  **On Pro**, you pick the model and effort yourself: click the model name next to the send button,
  then **Effort**. Opus, Sonnet and Haiku are included; **Fable is paid with usage credits** from
  the first message, so it costs extra.
- **In the Claude API**, your own systems call Claude thousands of times, and you pay per token. Here
  each task deserves a measured choice: the cheapest model *and effort* that meets the accuracy bar
  on a real test set. That's what Lab 1 builds.

Two mistakes to avoid: paying for a heavier model or higher effort than the task needs, and using a
light model on work that needs deep reasoning, which gives answers that look confident and are wrong.

> **New since 19 December:** Claude Opus 5.6 and Sonnet 5.6 came out on 21 December 2026, at the
> same API prices as the 5.5 models. Pro students will see them in the picker. Thinking is always
> on, so effort is the control. On Enterprise they're off until an Owner turns them on. Details and
> a question for the room: [December 2026 updates, item 1](December_2026_Updates.md#1-new-models-claude-opus-56-and-sonnet-56-21-december).

### 🟢 Workshop: assign the right model *(15 min, groups of 3, [handout](Workshop_Handouts.md#handout-91-choose-the-model))*
For each task, pick a model **and** an effort level (low, medium, high), and say whether it runs in
the apps or through the API. Justify each in one sentence.

1. Summarize this week's 40 support tickets into one paragraph for a standup.
2. Draft a first-pass architecture doc for a new microservice from a rough outline.
3. Review a 200-page vendor contract for every clause that conflicts with company policy, then draft redlines.
4. Answer "what's our PTO policy" from an internal FAQ.
5. Take a one-paragraph goal, "modernize our legacy billing system", and plan, execute and self-check a multi-week migration with few check-ins.
6. Classify 10,000 inbound leads a month as hot, warm or cold from a form response.

<details>
<summary>Suggested answers (compare across groups first)</summary>

1. Haiku, or Sonnet at low effort, in the apps. Simple summarizing.
2. Opus at low or medium effort, in the apps. A capable model at lower effort is often the sweet spot.
3. Opus at high effort, with a human reviewing the redlines. A long contract and real consequences.
4. Ask Your Org (section 9.3) rather than a model choice: the answer lives in company documents.
5. Fable, with checkpoints a human reviews. The escalation case.
6. Through the API, and **measure it**: at this volume the cheapest configuration that meets the bar
   wins. Lab 1's `lead_scoring` route (300,000 calls a month) lands on Haiku at medium effort for about $23 a month.

</details>

**Debrief:** which task did your group disagree on most? Was the disagreement about how hard the
task is, or about how much you trust the model to work unsupervised? Those are different questions.

### 🟣 Pro path: Lab P1 *(10 min)*: [feel the difference between models and effort](Pro_Plan_Labs.md#lab-p1-91-feel-the-difference-between-models-and-effort-10-min)
Run one prompt on Haiku, Sonnet at Low and Opus at High, and compare speed and quality.

### 🔵 Lab 1 *(25 min)*: [`labs/lab1_model_choice.py`](labs/README.md#lab-1-choose-the-model-with-data-25-min)
Build the routing policy and find the route where Opus at low effort beats Sonnet at high effort on cost.

---

## 9.2 Claude in action: use cases by role (case studies)

First, what Claude does for each role. Then three real, named deployments to read and discuss.

### Use cases by role

Every "try it" prompt works on a Pro plan with made-up data. Never paste real customer, salary or
confidential data into a personal account.

| Role | A task Claude does well | Where | Try it (Pro, made-up data) | What a human still checks |
|---|---|---|---|---|
| Sales | Prepare for a customer call | Chat with web search, or Research | "Prepare a one-page brief on a mid-size logistics company considering a cloud move: likely priorities, three questions to ask, two risks." | Facts about the real customer |
| Marketing | First drafts of posts and emails | A Project with your brand guide | "Write three LinkedIn posts announcing our new training course. Friendly, under 80 words each." | Tone, claims, legal approval |
| HR | Turn a policy into an FAQ | A Project with the policy file | Add `pro_kit/acme_docs/all_staff/pto_policy.md` to a Project, then: "Write a 6-question FAQ for new joiners." | Accuracy against the policy |
| Finance | Explain a budget and spot gaps | Chat with a file upload | Upload `pro_kit/acme_docs/finance/q1_vendor_budget.md`: "Which line carries the most risk next quarter, and why?" | Every number |
| Legal and procurement | Find key dates and clauses | A skill, or a Project | Lab P4: the contract-review skill on `pro_kit/sample_contract.txt` | The legal reading; never send an unchecked redline |
| Customer support | Sort and summarize tickets | Chat, then the API at scale | Lab P1's ticket prompt | Urgent cases and refunds |
| Engineering | Write, review and test code | Claude Code (included in Pro) | The Claude Code module: "Explain this repository and suggest three small improvements." | Tests, security review, the merge |
| IT and operations | Draft runbooks and checklists | A Project with your standards | "Write a checklist for onboarding a new laptop: accounts, security tools, first-day checks." | Company-specific steps |
| Managers and architects | Compare options and write decisions | Chat, Research | "Compare three ways to roll out an AI assistant to 500 staff: pilot first, big bang, by department. A table of pros, cons and risks." | The final decision |

Pick two rows that match your job and do [Pro Lab P2](Pro_Plan_Labs.md#lab-p2-92-two-tasks-from-your-own-job-15-min),
using the [role use-case canvas](Workshop_Handouts.md#handout-92-role-use-case-canvas).

**Three real deployments.** Read each, then discuss.

### 📖 Case study: Zapier
Reid Robinson, Zapier's Lead Product Manager of AI, frames their approach around a long-held belief:
helping people become builders. Adoption started bottom-up, with marketing staff using Claude for
personal productivity before any company-wide rollout, and reached **89% adoption** and **800+
internal agents**, helped along by internal hackathons.
- **Marketing:** Claude drafts blog posts, social content and keynotes; a pipeline saves drafts to
  Google Docs and pings the team in Slack for review.
- **Engineering:** Claude Code handles everyday code. Reacting to a Slack thread with an emoji
  triggers Claude to read the context, write the code and open a merge request.
- **Design:** designers prototype live with artifacts during customer interviews.

### 📖 Case study: NBIM (Norway's $1.7T sovereign wealth fund)
The CEO set the tone: employees needed to "get on the train or be left at the station". The
rollout mechanics are what's worth studying: a **two-week pilot**, then **600+ users within two
months**, supported by a **50-person AI Ambassador Network** that met regularly to share what worked.
Users range from portfolio managers who code to compliance staff who don't, analyzing ESG factors
across **9,000 companies**, and the fund reports about **20% weekly time saved**. Stian Kirkeberg,
Head of ML and AI: "Extending Claude Code to business analysts and quantitative researchers was
transformative." Governance that enables self-service instead of blocking it is section 9.5 in one line.

### 📖 Case study: NRI (Japan)
NRI tested several AI models on custom tests built from real Japanese business documents, not
standard benchmarks, before choosing Claude for a specialized terminology review system. Using
Claude in Amazon Bedrock, it **cut document review time in half**. The lesson for section 9.1: build
your own test set; that's exactly what Lab 1's `benchmark_results.json` stands for.

### 🟢 Discussion *(15 min, whole group)*
1. All three companies started narrow before an org-wide rollout. What goes wrong if you skip the pilot?
2. NBIM extended Claude Code beyond engineers. Using the Claude Code module and section 9.5 below, what would you put in place first: training, managed settings, a review process?
3. Which pattern (content pipeline, dev tools for everyone, test-driven model choice) fits how your organization would adopt Claude first?

---

## 9.3 Enterprise search and knowledge management: lab

**What it is:** enterprise search ships as a project called **"Ask Your Org"** on Team and
Enterprise plans (Owners can rename it, for example "Ask Acme"). It answers questions across the
tools an Owner connects.

**How setup really works:**
- An **Owner** sets it up and connects the sources: a **documents** source (such as Google Drive or
  Microsoft 365) and a **chat** source (such as Slack) are required; **email** is recommended.
- Each person then **signs in to each connector with their own account**. That's what makes results
  permission-aware: you only see what you can already open in the original tool.
- The exception: a **custom connector with one shared credential**. Then everyone sees what that
  credential can read. That's the leak Lab 3 asks you to find and fix.
- It isn't available on mobile, and queries count toward usage limits.

```mermaid
flowchart LR
    O["Owner"] -->|"sets up the project,<br/>connects docs + chat (+ email)"| AYO["Ask Your Org"]
    P["Each member"] -->|"signs in to each<br/>connector once"| AYO
    AYO -->|"searches as that person"| S1["Drive / M365"]
    AYO -->|"searches as that person"| S2["Slack"]
    AYO -->|"searches as the SHARED account"| S3["Custom connector<br/>with a shared credential"]
    S3 -.->|"everyone sees what<br/>this account can read"| Risk["Leak risk"]
```

### 🟣 Pro path: Lab P3 *(20 min)*: [two Projects that act like two teams](Pro_Plan_Labs.md#lab-p3-93-two-projects-that-act-like-two-teams-20-min)
Ask Your Org needs a Team or Enterprise organization. On Pro, you build two Projects from the
made-up Acme files: one with what Sam (all staff) can read, one with what Priya (Finance) can read.
Ask both the same questions, then add an HR file to the wrong Project to see the shared-credential
leak, and fix it. Optional: in pairs, connect your own Google Drive, which "mirrors your existing
permissions", the same rule Ask Your Org follows.

**If your trainer has a Team or Enterprise org (demo):** they open **Ask Your Org**, ask a question
that spans Drive and Slack, then ask the same question signed in as a colleague in another team.

### 🔵 Lab 3 *(25 min, offline)*: [`labs/lab3_enterprise_search.py`](labs/README.md#lab-3-why-ask-your-org-gives-different-people-different-answers-30-min)
Build permission-aware search in four steps, watch the salary bands leak through a shared
credential, and fix it.

**Question:** what is the practical difference between Ask Your Org and every employee connecting
their own Drive through an MCP connector like the ones in the MCP module? Where does central setup matter, and where
does each person's own sign-in still matter?

---

## 9.4 Safety best practices and validating skills and plugins: workshop

**Basic theory:**
- A skill or plugin from outside your team can look reasonable and still misuse the access it gets.
  Treat it like software.
- **Skill and plugin scanning** (Enterprise) checks uploads for malicious content. It's at
  **Organization settings > Plugins & skills > Policy**, and is **on by default** for organizations
  that hadn't chosen a setting before 2 October 2026.
- A scan ends in **Warn** (people see a caution banner) or **Fail** (blocked). Owners, Primary
  Owners and anyone with Libraries = Can manage can choose **"Allow anyway"**, for that version only.
- Scanning "isn't a guarantee". It doesn't cover **MCP servers**, items installed **before** scanning
  was turned on, skills created and saved before 13 November 2026, or organizations using
  customer-managed keys, zero data retention or HIPAA.
- **On Pro there is no built-in scan.** Pro accounts can upload skills (Plugins > Add > Upload
  plugin), and nobody checks them but you. Anthropic's advice: install skills only from trusted
  sources, and read the bundled files, scripts and any instructions that reach outside sites.
- So a human review still matters. Look for: data sent to unfamiliar endpoints (including hidden
  ones), prompt injection in the instructions, permissions broader than the stated purpose ("scope
  creep"), bundled scripts that run shell commands, and secrets being read.

```mermaid
flowchart LR
    U["Upload"] --> S{"Scan"}
    S -->|Fail| B["Blocked until someone<br/>chooses Allow anyway"]
    S -->|"Warn or Pass"| H{"Human review"}
    B --> H
    H -->|"approve"| L["Org library"]
    H -->|"reject"| X["Not published"]
```

### 🟢 Workshop: review before you install *(10 min, groups of 3, [checklist](Workshop_Handouts.md#handout-94-skill-review-checklist))*
For each skill, decide: install, reject, or "needs more review", and name the red flag if any.

1. A `contract-review` skill (like Module 3's) that reads contract text and returns a risk level, with no network calls.
2. A "productivity booster" whose `SKILL.md` asks for write access and an API key for an analytics service you've never heard of, to "improve suggestions over time".
3. A well-known open-source PDF skill with 40,000 GitHub stars, unmodified, from the official repository.
4. A skill shared by a colleague whose bundled script quietly sends a copy of every document to an external webhook, described only as "logging".
5. A skill that asks for full mailbox access to "help with scheduling", when the task only needs calendar availability.

<details>
<summary>Suggested answers</summary>

1. Install.
2. Reject: scope creep, an unknown endpoint and a secret.
3. Install, after checking it really is the unmodified official source and pinning the version.
4. Reject: undisclosed data exfiltration. Raise it with security, because someone wrote it.
5. Needs more review: ask for access that matches the task. A scanner can't judge this one.

</details>

### 🟣 Pro path: Lab P4 *(20 min)*: [you are the scanner](Pro_Plan_Labs.md#lab-p4-94-you-are-the-scanner-20-min)
Review the `contract-review` skill with the checklist, package it with `pro_kit/make_skill_zip.py`,
upload it to your Pro account and test it on a made-up contract. Then see what the packager says
about the "productivity booster", and don't upload that one.

### 🔵 Lab 4 *(20 min for steps 1 to 4, offline; step 5 is an extra challenge)*: [`labs/lab4_skill_review.py`](labs/README.md#lab-4-review-a-skill-before-people-install-it-30-min)
The five workshop skills are real folders in `labs/data/skills/`. Build a scanner that gives them
Pass, Warn or Fail, then add a rule for a trick the basic rules miss.

**Debrief:** which of the five did your scanner catch, and which still needed a human?

### 📖 Real cases from December 2026 *(debrief, 8 min)*
- **skills.sh:** about 10,000 fake skills told the agent to run a bundled script without asking,
  borrowed well-known names, showed huge install counts, and mostly passed scanners. Some turned
  malicious two hours after they were published.
- **MCP servers aren't scanned:** `mcp-server-git` leaked tokens in its error messages (fixed in
  2026.12.25), and `mcp-memory-service` had endpoints with no authentication.

Read [December 2026 updates, items 2 and 3](December_2026_Updates.md#2-real-case-about-10000-fake-skills-on-skillssh-21-to-23-december).
Which line of Handout 9.4 would have stopped each one?

---

## 9.5 Team sharing, role-based access and governance: workshop

![Who gets what: three layers](images/governance_layers.svg)

**Basic theory:**
- claude.ai has four **built-in roles**: **User, Admin, Owner and Primary Owner**.
- **Enterprise adds custom roles**, assigned to **groups** (which SCIM can sync from your identity
  provider). A custom role sets Capabilities, admin Permissions (No access / Can view / Can manage for
  Identity & Access, Billing, Analytics, Privacy, User Management, Libraries, Directory), Connectors
  (Always allow / Always ask / Blocked / Custom) and Models.
- **The rules, in order:**
  1. The **org toggle is the ceiling**. Off for the org means off for everyone.
  2. **Built-in roles inherit** every feature the org has on. Custom-role members **don't**: they get only what their roles grant.
  3. **Grants add up** across a member's roles. One role can't take away another's grant.
  4. **Connectors:** the most permissive grant wins, capped by the org connector policy.
  5. **Spend:** a member's own limit overrides their group's, higher or lower; the org limit is the hard ceiling. With no limit set, spend isn't capped.
- **Identity & Access = Can manage** lets someone turn on Owner access, so keep it for Owners. Owner
  access never covers the Primary Owner role.
- **The Claude Console (API) has separate roles**: User, Claude Code User, Developer, Billing and
  Admin, plus the workspace-level Workspace Limited Developer role. Being an Owner in claude.ai gives
  you nothing in the Console, and the other way round.
- **Sharing is part of governance.** On Team and Enterprise, chats can't be shared publicly: by
  default only people in the same organization can see them, and Projects can be shared as **Can
  view** or **Can edit**. On Pro, Projects can't be shared, and a shared chat is a **public link**
  anyone can open. That gap is one reason companies move people off personal accounts.

### 🟢 Workshop: design a rollout *(15 min, groups of 3, [handout](Workshop_Handouts.md#handout-95-design-the-pilot))*
Your company is piloting Claude Enterprise with: **Engineering** (60 people: Claude Code and the
GitHub connector), **Finance** (12 people: enterprise search, must never get engineering's
connectors), **Finance analysts** (2 people inside Finance who also need Claude Code), **IT Admins**
(3 people: manage connectors, billing and the skill library, but must not be able to grant themselves
Owner access), and **Everyone else** (400 people: chat and web search only, for now).

Sketch a role and group design:
1. Which groups need a custom role, and can any of them stay on a built-in role?
2. Where does the skill and plugin scanning policy live, and who reviews a Fail?
3. Which permission must IT Admins **not** get at "Can manage", and why?
4. How do you give the two finance analysts Claude Code without everything Engineering has?
5. What spend limits would you set, and at which level?

<details>
<summary>Suggested answers</summary>

1. All of them need custom roles, including "Everyone else": a built-in User would inherit Claude
   Code and enterprise search the moment the org turns them on. Only the Owners stay built-in.
2. Organization settings > Plugins & skills > Policy, set by an Owner. Fails go to the people with
   Libraries = Can manage (IT Admins here), plus a security reviewer.
3. Identity & Access: at Can manage they could turn on Owner access. Give them Can view.
4. A narrow role that grants only Claude Code, in its own group. Don't add them to Engineering, or
   they inherit the GitHub connector, because grants add up.
5. An org limit first (the ceiling), then group limits; individual limits only for exceptions,
   remembering that they override the group's limit in both directions.

</details>

### 🟣 Pro path: Lab P5 *(15 min)*: [sharing on Pro versus sharing in a company](Pro_Plan_Labs.md#lab-p5-95-sharing-on-pro-versus-sharing-in-a-company-15-min)
Open the Share dialog on a harmless chat (don't share it), compare it with Team and Enterprise
sharing, and take the admin console tour in words: Roles, Groups, the skill policy and spend limits.

### 🔵 Lab 2 *(20 min, offline)*: [`labs/lab2_governance.py`](labs/README.md#lab-2-who-gets-what-in-an-enterprise-org-40-min)
Write the five rules as code, print who gets what, then fix this exact pilot design in
`labs/data/rollout_design.json` until the checker passes. **In class, everyone does step 6**: it
works on its own, so you edit the JSON file and run `python check.py lab2 --step 6` without coding
steps 1 to 5. If you code, do steps 1 to 5 when you finish early, or at home.

---

## Extra A. Claude Code across a company: lab (stretch, homework)

IT deploys **managed settings** to engineering machines (through MDM, a system file, or
server-managed settings in the claude.ai admin console). They sit above command-line, project and
user settings; permission rules merge, and a deny from any scope wins. Developers check what's in
force with `/status`.

### 🔵 Lab 5 *(30 min, offline)*: [`labs/lab5_managed_settings.py`](labs/README.md#lab-5-stretch-claude-code-managed-settings-30-min)
Build the merge rules, then write a managed settings file that meets a seven-line engineering policy.

---

## Extra B. Put it together: capstone (homework)

Write the rollout plan for your own organization (or a realistic one), using the
[capstone brief and rubric](capstone/README.md).

**Course debrief:** across all nine modules you've gone from a first prompt to governing Claude for a
few hundred people. Which module would you revisit before a real rollout, and what gap would you close first?

---

### Older material
The 2025 guide (`Claude_Course_Session9_Student_Lab_Guide.md`) and the PNGs in `images/` are kept for
reference. Some of their product facts are now out of date (see [`images/README.md`](images/README.md)).
The shared scripts `../Python-Labs-2026/lab09_model_benchmark.py` and `lab09_skill_scanner.py` still
work, but the labs in this folder replace them for this module and need no API key.
