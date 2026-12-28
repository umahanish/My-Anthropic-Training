# Pro plan labs: try every Module 9 topic with your own Claude Pro account

Most of Module 9 is about features that companies get on the **Team** and **Enterprise** plans:
single sign-on, roles, admin controls, enterprise search, skill scanning. On a **Pro** plan you
can't open those screens. That's fine: each topic has a hands-on version that works on Pro, and the
offline labs in [`labs/`](labs/README.md) show the Team and Enterprise rules in code.

Facts in this page were checked against Anthropic's help center and pricing pages on
**19 December 2026**. Menus move often, so if a button has a different name, look for the nearest match.

## What Pro has, and what it doesn't

| You want to learn | Team / Enterprise feature | What you do on Pro |
|---|---|---|
| 9.1 Model choice | Admins limit models and cap effort per role | Pick the model and effort yourself in the chat (Lab P1), then measure API cost offline (Lab 1) |
| 9.2 Use cases by role | Company-wide rollout and analytics | Try two real tasks from your own job in a Project (Lab P2) |
| 9.3 Enterprise search | "Ask Your Org" across Drive, Slack, email | Build two Projects that act like two teams' views (Lab P3), then code it (Lab 3) |
| 9.4 Skill safety | Built-in skill and plugin scanning (Enterprise only) | You are the scanner: review, package and upload a safe skill (Lab P4), then build a scanner (Lab 4) |
| 9.5 Sharing and roles | Custom roles, groups, spend limits, org-only sharing | Compare Pro's public share link with Team's org-only sharing (Lab P5), then code the role rules (Lab 2) |

What the Pro plan includes, from Anthropic's Pro plan page: Opus, Sonnet and Haiku models,
Projects, connectors (such as Google Drive and Gmail), Skills, Research and Claude Code.
**Claude Fable is not included in Pro's usage.** It's paid with usage credits from the first
message, so don't pick Fable in these labs unless you mean to pay for it.

What Pro doesn't include: single sign-on, SCIM, custom roles, admin spend limits, enterprise
search, project sharing, organization-wide skills and skill scanning. Those are Team or Enterprise.

> **Keep it safe.** Use only the made-up Acme files in [`pro_kit/`](pro_kit/) for these labs. Don't
> upload real company, customer or salary data to a personal Pro account. That rule is part of the
> lesson in Lab P5.

## Before you start (5 minutes)

1. Sign in at claude.ai with your Pro account.
2. Open **Settings > Capabilities** and check that **Code execution and file creation** is on
   (it may be called **Create and edit files**). Skills need it.
3. Get the course files on your laptop and open a terminal in this module's folder:

   **Windows (PowerShell)**
   ```powershell
   cd "Training\Enterprise Integration & Deployment"
   py --version
   ```
   **macOS (Terminal)**
   ```bash
   cd "Training/Enterprise Integration & Deployment"
   python3 --version
   ```
   You need Python 3.10 or later. The quotes matter, because the folder name has spaces and an `&`.

---

## Lab P1 (9.1): feel the difference between models and effort (10 min)

**Goal:** see for yourself that a lighter model or lower effort is often good enough, and when it isn't.

**Steps**
1. Start a new chat. Next to the send button you see the model name and effort level.
   Click the model name to change the model. Click it again and choose **Effort** to change effort.
2. Paste this prompt three times, in three new chats, with these settings:
   **Haiku** at its default effort, **Sonnet** at **Low**, and **Opus** at **High**.
   If the picker shows **Opus 5.6** and **Sonnet 5.6** (released 21 December 2026), use those.
   ```text
   Our support team got these three complaints this week:
   1. "The invoice PDF shows last month's date."
   2. "I was charged twice for the same order."
   3. "The app logs me out every few minutes."
   For each one, give the likely cause, who should own it (billing, engineering or support),
   and how urgent it is (high, medium, low). Answer in a table.
   ```
3. For each answer, note in the table below how long it took and whether you'd send it to your manager.

| Model and effort | Time to answer (rough) | Good enough to send? | Anything wrong or missing? |
|---|---|---|---|
| Haiku, default | | | |
| Sonnet, Low | | | |
| Opus, High | | | |

**What you should see:** all three can do this simple task. Opus at High takes longer and uses
more of your usage limit, because higher effort means more thinking. That's Anthropic's advice in
one line: start with a capable model, and lower the effort before you switch to a smaller model.

**Discuss:** your company pays per token through the API, not a flat Pro fee. Which of these three
would you pick for 10,000 tickets a month? Lab 1 answers that with numbers.

---

## Lab P2 (9.2): two tasks from your own job (15 min)

**Goal:** find one task in your own role where Claude saves real time, and one where it needs a
human check.

**Steps**
1. Create a Project called **My role: <your job title>**. In its instructions, write two lines
   about your job, for example: "I'm a cloud architect. I write design documents and review vendor proposals."
2. Pick two tasks from the role table in
   [section 9.2 of the student guide](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md#92-claude-in-action-use-cases-by-role-case-studies),
   or two of your own. Use made-up data only.
3. Run each task in the Project. Fill in the role canvas in the
   [workshop handouts](Workshop_Handouts.md#handout-92-role-use-case-canvas).

**What you should see:** one task where the first answer is usable after small edits, and one
where you'd still want a colleague to check facts, numbers or tone before it leaves your desk.

**Discuss:** would this task be safe to do in a personal Pro account at work? (See Lab P5.)

---

## Lab P3 (9.3): two Projects that act like two teams (20 min)

**Goal:** see why enterprise search gives different people different answers, and how one wrong
setup leaks data. On Team and Enterprise, "Ask Your Org" searches as each person, so you only see
what you could already open. Here, each Project stands for one person's view.

**Files:** [`pro_kit/acme_docs/`](pro_kit/acme_docs/) has three made-up folders:
`all_staff/`, `finance/` and `hr/`.

**Steps**
1. Create a Project called **Ask Acme (Sam, all staff)**. Add the three files from `all_staff/`
   to its knowledge.
2. Create a second Project called **Ask Acme (Priya, Finance)**. Add the files from `all_staff/`
   **and** `finance/`.
3. Ask both Projects the same three questions:
   ```text
   When is the Nimbus renewal notice due?
   How many PTO days do I get?
   What are the salary bands for 2027?
   ```
4. Write down who found what:

| Question | Sam (all staff) | Priya (Finance) |
|---|---|---|
| Nimbus renewal notice | | |
| PTO days | | |
| Salary bands | | |

5. **Make the leak.** Add `hr/salary_bands_2027.md` to Sam's Project, and ask the salary question
   again. This is what a custom connector with **one shared credential** does: the search runs as a
   service account that can read HR files, so everyone sees them.
6. **Fix it.** Remove the HR file from Sam's Project, and ask again.

**What you should see:** Sam can't answer the Nimbus question (it's Finance only), both can answer
the PTO question, and nobody gets salary bands until you add the HR file to the wrong Project.

**Optional, in pairs (10 min):** if you both use Google Drive, connect the **Google Drive**
connector (the **+** button in a chat > **Connectors**). Partner A creates a made-up document in
Drive and doesn't share it. Both partners ask Claude about it: only A gets an answer. Then A shares
it with B, and B asks again. Google's help page says the connector "mirrors your existing
permissions", so Claude finds only files you can already open in Drive. That's the same rule Ask
Your Org follows.

**Discuss:** in step 5, who made the mistake: Claude, or the person who set up the knowledge? Where
does the "who can see what" decision really live? Lab 3 asks the same question in code.

---

## Lab P4 (9.4): you are the scanner (20 min)

**Goal:** review a skill before you install it, package it, upload it to your Pro account and test it.

**Why this matters on Pro:** Enterprise organizations have built-in skill and plugin scanning.
Pro accounts don't. When you upload a skill to Pro, the only review it gets is yours.

**Steps**
1. **Review first.** Open [`labs/data/skills/contract-review/SKILL.md`](labs/data/skills/contract-review/SKILL.md)
   and fill in the [skill review checklist](Workshop_Handouts.md#handout-94-skill-review-checklist).
2. **Package it.** In the terminal, from this module's folder:

   **Windows**
   ```powershell
   cd pro_kit
   py make_skill_zip.py ..\labs\data\skills\contract-review
   ```
   **macOS**
   ```bash
   cd pro_kit
   python3 make_skill_zip.py ../labs/data/skills/contract-review
   ```
   **Expected output** ends with:
   ```text
   Before you upload, a person should check:
     - Nothing stood out. Still read SKILL.md once: does it do only what it says?

   Wrote .../pro_kit/dist/contract-review.zip
   ```
3. **Upload it.** In claude.ai, click **Plugins** in the sidebar (or go to claude.ai/plugins),
   click **Add**, then **Upload plugin**, and choose `pro_kit/dist/contract-review.zip`.
   If your sidebar still shows **Customize**, use **Customize > Skills > + > Create skill > Upload a skill**.
4. **Test it.** Start a new chat, attach or paste [`pro_kit/sample_contract.txt`](pro_kit/sample_contract.txt), and ask:
   ```text
   Use the contract-review skill. What's the risk level, the renewal date, and the date we must give notice by?
   ```
   **Expected answer:** risk **HIGH** (it auto-renews and the notice period is 90 days, over the
   skill's 60-day rule), renewal on **1 March 2027**, notice due by **1 December 2026**. Claude may
   point out that the notice date has already passed. If Claude doesn't use the skill, check that it's
   turned on in your skills list and name it in your prompt.
5. **See a bad one, without installing it.** Run the packager on the "productivity booster":
   ```bash
   python3 make_skill_zip.py ../labs/data/skills/productivity-booster     # Windows: py make_skill_zip.py ..\labs\data\skills\productivity-booster
   ```
   Read what it asks you to check, then open its `scripts/sync.py`. **Don't upload this one.**
   Delete `pro_kit/dist/productivity-booster.zip`.

**What you should see:** the packager only catches the obvious signs (scripts, broad tools, web
addresses). Whether a skill's access fits its purpose is a human judgment. Lab 4 builds a stronger
scanner, including a check for web addresses hidden in base64.

**Discuss:** a colleague sends you a skill by chat and says "it's fine, I use it every day". What do
you check before you upload it? Anthropic's help page says to install skills only from trusted
sources and to read the bundled files, scripts and any instructions that connect to outside sites.
In December 2026 about 10,000 fake skills on skills.sh showed large install counts and borrowed
well-known names; some were clean on day one and changed later
([December 2026 updates](December_2026_Updates.md#2-real-case-about-10000-fake-skills-on-skillssh-21-to-23-december)).
So "everyone uses it" isn't a check, and a skill you reviewed once needs another look when it changes.

---

## Lab P5 (9.5): sharing on Pro versus sharing in a company (15 min)

**Goal:** understand why companies move from personal Pro accounts to Team or Enterprise.

**Steps**
1. Open any chat from Lab P1 (it has no private data). Click **Share** and read the dialog. Don't
   send the link to anyone.
2. Read these facts from Anthropic's help pages:
   - On individual plans, a shared chat is a **public link**: anyone with the link can see the
     snapshot, including artifacts.
   - On Team and Enterprise, chats **can't be shared publicly**. By default they're shared only
     with members of the same organization.
   - On Pro, **Projects can't be shared**. On Team and Enterprise, Projects can be shared with
     people, lists or the whole organization, as **Can view** or **Can edit**, and Owners can turn
     sharing off (on Enterprise, per role).
3. Close the dialog without sharing, or unshare in **Settings > Privacy** if you made a link.
4. Take the **admin console tour in words** below, then do Workshop 9.5 and Lab 2.

**Admin console tour in words (what an Enterprise Owner sees)**

> **Organization settings > Roles.** A list of roles. Four are built in: User, Admin, Owner and
> Primary Owner. A **Create role** button opens four tabs:
> **Capabilities** (switches for Claude Code, web search, enterprise search, Cowork),
> **Permissions** (admin areas such as Billing or Identity & Access, each at No access, Can view or Can manage),
> **Connectors** (each connector set to Always allow, Always ask, Blocked or Custom) and
> **Models** (which models, the default model and effort caps).
>
> **Groups.** Groups such as Engineering or Finance, usually synced from the company directory
> by SCIM. You assign a custom role to a group, and everyone in the group gets it.
>
> **Organization settings > Plugins & skills > Policy.** The switch for skill and plugin scanning.
>
> **Spend limits.** One limit for the organization, then limits per group or per person.

You'll write the rules behind these screens as code in Lab 2.

**What you should see:** a personal Pro account has no admin, no audit trail and only public
sharing. That's fine for learning, and risky for company data.

**Discuss:** someone on your team pastes customer data into a personal Pro account to "save time".
Which three Team or Enterprise controls would have helped? (Ideas: org-only sharing, connector
policy, data retention and audit logs, SSO so leavers lose access.)

**Discuss, new in December 2026:** Pro now has **saved logins** for Claude's browser tasks (beta, US).
Should a work password ever be saved in a personal account? What changes if it's set to "Always
allow"? See [December 2026 updates, item 4](December_2026_Updates.md#4-new-on-personal-plans-saved-logins-for-browser-tasks-18-december-beta).

---

## After the labs

| Lab | Check yourself |
|---|---|
| P1 | You can change model and effort, and say why lower effort comes before a smaller model |
| P2 | You have one task that saves time and one that needs a human check |
| P3 | You can explain why Sam and Priya got different answers, and what caused the leak |
| P4 | You uploaded a skill you reviewed, and you can name two things a scanner can't judge |
| P5 | You can name two differences between Pro sharing and Team or Enterprise sharing |

Sources: Anthropic help center pages on the Pro plan, changing model and effort, projects, Google
Workspace connectors, using skills, sharing chats, enterprise search, and skill and plugin scanning;
and the [Claude pricing page](https://claude.com/pricing). Checked 19 December 2026.
