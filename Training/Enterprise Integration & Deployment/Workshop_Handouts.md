# Module 9 workshop handouts

One handout per topic. Print them, or copy the tables into a shared document for your group.
Each handout has a goal, what to fill in, and questions for the group discussion. Suggested
answers are in the [student guide](Claude_Course_Session9_Student_Lab_Guide_2026_Claude.md) and
the [trainer guide](TRAINER_GUIDE.md).

---

## Handout 9.1: choose the model

**Goal:** pick a model and an effort level for each task, and say where it runs.
**Time:** 15 minutes, groups of 3.

**Remember:** in the Claude apps, start with Opus and lower the effort before you switch to a
smaller model. In the API you pay per token, so measure: the cheapest model and effort that meets
the accuracy bar wins.

| # | Task | Apps or API? | Model | Effort (low / medium / high) | One-line reason |
|---|---|---|---|---|---|
| 1 | Summarize this week's 40 support tickets for a standup | | | | |
| 2 | First draft of an architecture doc from a rough outline | | | | |
| 3 | Review a 200-page vendor contract against company policy, then draft redlines | | | | |
| 4 | Answer "what's our PTO policy?" from an internal FAQ | | | | |
| 5 | Plan and run a multi-week migration with few check-ins | | | | |
| 6 | Sort 10,000 inbound leads a month into hot, warm or cold | | | | |

**Discuss**
1. Which task did your group disagree on most? Was it about how hard the task is, or how much you
   trust Claude to work alone?
2. For task 6, what would you need to measure before you choose?
3. Which task should keep a human check whatever model you pick?

---

## Handout 9.2: role use-case canvas

**Goal:** turn "Claude could help my team" into one specific task you can measure.
**Time:** 20 minutes, alone, then share in pairs.

| Question | Your answer |
|---|---|
| My role | |
| The task (one sentence) | |
| How often I do it, and how long it takes today | |
| What I give Claude (files, notes, data) | |
| What good output looks like | |
| Which surface: chat, a Project, Claude Code, or the API | |
| What a human must still check | |
| Risk if Claude gets it wrong (low / medium / high) | |
| Time saved per week, if it works | |
| Data I must **not** paste in | |

**Discuss**
1. Which task in your pair saves the most time? Which carries the most risk?
2. Would this task need a company account (Team or Enterprise), or is it fine on a personal plan?
3. How would you prove the time saving to your manager after four weeks?

---

## Handout 9.3: who can find what

**Goal:** predict what enterprise search shows each person, before you try it.
**Time:** 10 minutes, then do Pro Lab P3 or Lab 3.

**Remember:** enterprise search signs each person in to each source with their own account. The
exception is a custom connector with one shared credential.

| Document | Who may read it in the source | Sam (all staff) finds it? | Priya (Finance) finds it? |
|---|---|---|---|
| PTO policy | All staff | | |
| Nimbus renewal notes | Finance | | |
| Salary bands 2027 (HR wiki on a shared HR service account) | HR | | |

**Discuss**
1. Did the search ever decide who sees what? Where does that decision really live?
2. Your company wants a custom connector to an internal wiki. What do you ask the team building it?
3. Which of your company's tools would you connect first, and which never?

---

## Handout 9.4: skill review checklist

**Goal:** decide whether a skill is safe to install, before anyone uses it.
**Time:** 5 minutes per skill.

Skill name: ______________________  From: ______________________

| Check | Yes / No | Notes |
|---|---|---|
| I know who wrote it, and the source is trusted | | |
| The description says clearly what it does and when to use it | | |
| It asks only for the tools it needs (no `Bash` or `Write` without a reason) | | |
| Its scripts do only what the description says (I read each one) | | |
| It sends data only to sites on our allowlist (no hidden or encoded web addresses) | | |
| It doesn't read API keys, tokens or passwords | | |
| The connector access it asks for fits the task (calendar, not the whole mailbox) | | |
| It doesn't tell me to skip review or trust it ("no review needed") | | |
| It doesn't tell the agent to run a script or command without asking me | | |
| I pinned the exact version I reviewed, and I'll review it again when it changes | | |

**Decision:** Install / Reject / Needs more review. **Reason:** ______________________

**Discuss**
1. Which checks could a program do, and which need a person?
2. On Enterprise, who can choose "Allow anyway" on a failed scan? Does it carry over to the next version?
3. On a Pro account there's no built-in scan. Who is the reviewer?
4. A skill shows 200,000 installs and the name of a well-known vendor. What does that prove? (See
   the skills.sh case in [December 2026 updates](December_2026_Updates.md#2-real-case-about-10000-fake-skills-on-skillssh-21-to-23-december).)

---

## Handout 9.5: design the pilot

**Goal:** give each group exactly what it needs, and nothing more.
**Time:** 15 minutes, groups of 3, then fix the same design in Lab 2 step 6.

**The pilot:** Engineering (60 people: Claude Code and GitHub), Finance (12: enterprise search,
never engineering's connectors), Finance analysts (2 inside Finance: also Claude Code), IT Admins
(3: manage connectors, billing and the skill library, but must not be able to make themselves
Owners), Everyone else (400: chat and web search only, for now).

| Group | Built-in or custom role? | Capabilities | Connectors | Admin permissions | Spend limit |
|---|---|---|---|---|---|
| Engineering | | | | | |
| Finance | | | | | |
| Finance analysts | | | | | |
| IT Admins | | | | | |
| Everyone else | | | | | |

**The five rules:** (1) the org switch is the ceiling, (2) built-in roles get every feature the org
has on, custom roles don't, (3) custom grants add up, (4) connectors take the most permissive grant,
capped by the org policy, (5) a person's own spend limit beats their group's, up or down.

**Discuss**
1. Why can't "Everyone else" stay on the built-in User role?
2. How do the two finance analysts get Claude Code without the GitHub connector?
3. Which admin permission must IT Admins not have at "Can manage", and why?
4. Many people start with personal Pro accounts. Which risks does moving to Team or
   Enterprise remove? (Think: sharing, leavers, audit, data retention.)
