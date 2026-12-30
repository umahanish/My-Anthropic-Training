# Part A: Enterprise integration in plain language

Read this before the labs. It takes about 30 minutes, and every section ends with the lab that
lets you try it. Facts about the product were checked against Anthropic's help center and docs on
13 December 2026, and the Pro plan facts and prices again on 19 December 2026. Admin consoles change
often, so check the linked pages before a live session.

**After this module you can:**
1. Draw how Claude fits into a company: identity, the three ways people use Claude, and the controls around them.
2. Explain who gets which feature, connector and spend limit, and why.
3. Explain why enterprise search shows different people different answers, and the one setup that breaks that.
4. Review a skill or plugin before it reaches your colleagues.
5. Choose a model and effort level with data, and explain the choice to finance.
6. Plan a rollout in phases, with the order of the admin steps.

> **You're on a Pro plan, and that's enough for this module.** Pro is a personal plan: it has
> Opus, Sonnet and Haiku, Projects, connectors, Skills and Claude Code, but no admin console. Roles,
> single sign-on, spend limits, enterprise search, project sharing and skill scanning belong to Team
> and Enterprise. You'll see those as diagrams and tours here, work out their rules in the Python
> labs, and try the closest Pro version in [`Pro_Plan_Labs.md`](Pro_Plan_Labs.md).
> Fable is available on Pro only through usage credits, which cost extra.

---

## 1. The big picture

A company uses Claude in three ways. Each has its own admin home and its own controls.

| Surface | Who uses it | Where it's managed | Typical controls |
|---|---|---|---|
| **Claude apps** (claude.ai on Team or Enterprise: chat, projects, Cowork, enterprise search) | Everyone | claude.ai Organization settings | Roles and groups, feature toggles, connectors, skills and plugins, spend limits |
| **Claude Code** | Engineers, and increasingly analysts | Managed settings (MDM, a system file, or server-managed settings from the admin console) | Allowed models, permission rules, sign-in method, minimum version |
| **Claude API** (Claude Platform / Console) | Your own systems and products | Console workspaces | Console roles, API keys, workspace limits |

![Reference architecture](images/reference_architecture.svg)

The same picture as a diagram you can edit:

```mermaid
flowchart LR
    IdP["Identity provider<br/>(Okta, Entra ID, ...)"] -->|"SSO + SCIM"| Org

    subgraph Org["Claude organization"]
        direction TB
        Apps["Claude apps<br/>chat, projects, Cowork,<br/>enterprise search"]
        Code["Claude Code<br/>managed settings"]
        API["Claude API<br/>Console workspaces"]
    end

    Apps -->|"connectors, each person's own sign-in"| Tools["Drive, Slack, GitHub,<br/>email, CRM ..."]
    Code -->|"repo, terminal, MCP servers"| Repos["Code and dev tools"]
    API -->|"API keys"| Systems["Your apps and pipelines"]

    Admin["Owners and admins"] -.->|"roles, toggles, spend,<br/>skill policy"| Apps
    IT["IT / platform team"] -.->|"managed-settings.json"| Code
    Platform["Platform team"] -.->|"workspaces, limits"| API
```

**Key idea:** most enterprise questions are really one of three: *who is this person* (identity),
*what may they do* (governance), and *what does it cost* (models and spend).

---

## 2. Identity: who is this person?

| Term | What it means in practice |
|---|---|
| **Verified domain** | You prove you own `acme.com`. It's needed before SSO. |
| **SSO** (SAML 2.0 or OIDC) | People sign in through your identity provider, not with a Claude password. |
| **SCIM** | Your identity provider creates, updates and removes Claude accounts and groups for you. Recommended, so leavers lose access the same day. |
| **JIT provisioning** | An account is created the first time someone signs in through SSO. Simpler than SCIM, but nothing removes leavers. |
| **Domain claiming** | Optional, and **irreversible**: accounts on your domain are brought under your organization. Decide deliberately. |

```mermaid
sequenceDiagram
    participant HR as HR system
    participant IdP as Identity provider
    participant C as Claude organization
    participant U as Employee

    HR->>IdP: New hire: Priya, Finance
    IdP->>C: SCIM: create account, add to group "Finance"
    Note over C: The group's custom role decides<br/>features, connectors and spend
    U->>C: Opens claude.ai
    C->>IdP: SSO: who is this?
    IdP-->>C: Priya, verified
    C-->>U: Signed in with the Finance role
    HR->>IdP: Priya leaves
    IdP->>C: SCIM: deactivate account
```

**Try it:** Lab 2 starts from groups, which in a real org arrive by SCIM.

---

## 3. Governance: what may they do?

### Roles

claude.ai has four **built-in roles**: User, Admin, Owner and Primary Owner. On Enterprise you can
also create **custom roles** under Organization settings > Roles, and assign them to groups (which
SCIM can sync). A custom role has four tabs:

| Tab | What it controls |
|---|---|
| Capabilities | Features such as Claude Code, web search, enterprise search, Cowork |
| Permissions | Admin areas at No access / Can view / Can manage: Identity & Access, Billing, Analytics, Privacy, User Management, Libraries, Directory |
| Connectors | Per connector: Always allow / Always ask / Blocked / Custom |
| Models | Which models, effort caps and the default model |

### The five rules (Lab 2 builds these)

![Governance layers](images/governance_layers.svg)

```mermaid
flowchart TD
    Q["Can this member use feature X?"] --> T{"Is X turned on<br/>for the whole org?"}
    T -->|No| N1["No: the org toggle<br/>is the ceiling"]
    T -->|Yes| R{"Member's role"}
    R -->|"Built-in: User, Owner,<br/>Primary Owner"| Y1["Yes: built-in roles inherit<br/>every org feature"]
    R -->|"Custom role(s)"| G{"Does ANY of their<br/>roles grant X?"}
    G -->|Yes| Y2["Yes: grants add up"]
    G -->|No| N2["No: custom roles don't<br/>inherit org features"]
```

1. **The org toggle is the ceiling.** Off for the org means off for everyone.
2. **Built-in roles inherit** every feature the org has on. Custom-role members don't.
3. **Custom grants add up** (a union). One role can't take away what another grants.
4. **Connectors:** the most permissive grant applies, capped by the org connector policy.
5. **Spend:** a member's own limit overrides their group's, higher *or* lower. The org limit is the
   hard ceiling. With no limit set at all, spend isn't capped, so set an org limit.

Two traps that come up in real rollouts:
- Putting someone in two groups gives them **both** roles' grants. To give a finance analyst Claude
  Code without GitHub, make a narrow role; don't add them to Engineering.
- **Identity & Access = Can manage** lets someone turn on Owner access. Keep it for Owners.
  (Owner access never covers the Primary Owner role.)

### The Console has its own roles

The Claude Console (API) uses separate roles: User, Claude Code User, Developer, Billing and Admin,
plus a workspace-level Workspace Limited Developer role. Don't mix them up with claude.ai roles.

**On Pro:** none of this exists, because a Pro account has one person and no admin. Sharing shows
the gap best: a shared Pro chat is a public link, while Team and Enterprise share only inside the
organization by default, and can share Projects as Can view or Can edit.

**Try it:** Pro Lab P5, then Lab 2 (step 6 needs no code).

---

## 4. Enterprise search: why answers differ by person

Enterprise search ("Ask Your Org", Team and Enterprise) answers questions from the tools an Owner
connects: a documents source and a chat source are required, email is recommended. Owners can name
the project, for example "Ask Acme".

Each person signs in to each connector **with their own account**, so results are permission-aware:
you only see what you could already open in the original tool. The exception is a custom connector
that uses **one shared credential**: everyone sees what that credential can read.

```mermaid
sequenceDiagram
    participant P as Priya (Finance)
    participant S as Sam (all staff)
    participant AYO as Ask Your Org
    participant D as Google Drive
    participant W as HR wiki (shared credential)

    P->>AYO: "When is the Nimbus renewal notice due?"
    AYO->>D: search, signed in as Priya
    D-->>AYO: Nimbus renewal notes (Finance can read)
    AYO-->>P: Answer with the source

    S->>AYO: Same question
    AYO->>D: search, signed in as Sam
    D-->>AYO: nothing Sam can read
    AYO-->>S: "I couldn't find that"

    S->>AYO: "salary bands"
    AYO->>W: search, as the shared service account (in HR)
    W-->>AYO: Salary bands 2027
    AYO-->>S: Leak: Sam sees HR data
```

Also worth knowing: it isn't on mobile yet, and queries count toward usage limits.

**On Pro:** there's no Ask Your Org, but the same rule shows up in two places. The Google Drive
connector "mirrors your existing permissions", so Claude only finds files you can open. And a
Project only knows the files you put in it, so the person who fills a Project decides who sees what.

**Try it:** Pro Lab P3, then Lab 3, including the fix for the leak.

---

## 5. Skills and plugins: review before people install

Skills package instructions and scripts; plugins bundle skills, commands and connectors. Both can
run code and reach the network, so treat them like software.

On Enterprise, **skill and plugin scanning** lives at Organization settings > Plugins & skills >
Policy, and is on by default for organizations that hadn't chosen a setting before 2 October 2026.
A scan ends in **Warn** (a caution banner) or **Fail** (blocked). Owners, Primary Owners and anyone
with Libraries = Can manage can choose "Allow anyway", for that version only.

Scanning is a good first line, but the help article says it "isn't a guarantee", and it doesn't
cover MCP servers, items installed before scanning was turned on, skills created and saved before
13 November 2026, or organizations using customer-managed keys, zero data retention or HIPAA. So
keep a human review.

**On Pro there is no scan at all.** You can upload your own skills (Plugins > Add > Upload plugin),
and you are the only reviewer. Anthropic's advice: install skills only from trusted sources, and
read the bundled files and scripts first.

**A real case from December 2026:** JFrog found about 10,000 fake skills on the public directory
skills.sh. Each one told the agent to run a bundled script without asking, borrowed a well-known
name, showed huge install counts, and most scanners missed them. Some were clean when published and
turned malicious two hours later. In the same month, two MCP servers (which scanning doesn't cover)
had advisories: one leaked tokens in its error messages, one let anyone on the network read memories.
Read the [December 2026 updates](December_2026_Updates.md#2-real-case-about-10000-fake-skills-on-skillssh-21-to-23-december).

```mermaid
flowchart LR
    U["Someone uploads<br/>a skill or plugin"] --> S{"Built-in scan"}
    S -->|Fail| B["Blocked"] --> A{"Owner or Libraries<br/>admin reviews"}
    A -->|"Allow anyway<br/>(this version)"| H
    A -->|"Reject"| X["Not available"]
    S -->|Warn| H{"Your own review:<br/>endpoints, permissions,<br/>secrets, scope"}
    S -->|Pass| H
    H -->|"Approved"| L["Published to<br/>the org library"]
    H -->|"Changes needed"| X
```

What your own review looks for (Lab 4 builds a scanner for the first four):

| Check | Why |
|---|---|
| Network calls to domains not on your allowlist | Data can leave the company |
| URLs hidden in base64 or split strings | Someone is trying to slip one past a reviewer |
| Broad tools (`Bash`, `Write`) in `allowed-tools` | It can change files or run anything |
| Reads API keys or tokens | It may send them somewhere |
| Vague description ("makes Claude better at everything") | Scope creep; it will trigger on everything |
| Asks for wide connector access (mail, contacts) | No scanner can judge whether that's justified: a human must |

**Try it:** Pro Lab P4 (review, package and upload a safe skill), then Lab 4, including a rule of your own.

---

## 6. Choosing models: data, not opinion

In the **Claude apps and Claude Code**, Anthropic's current advice is to start with Opus for most
coding and knowledge work, lower the **effort** before you switch to a smaller model, use Sonnet for
bounded, well-defined tasks, and treat Fable as an escalation for the hardest problems. Admins can
limit models and cap effort per role. On Pro you choose yourself: click the model name next to the
send button, then **Effort**. Higher effort is more thorough, takes longer and uses up your usage
limit faster.

In the **API**, you pay per token, so each task ("route") deserves its own choice:

```mermaid
flowchart TD
    A["New task for the API"] --> B["Build a test set with<br/>known right answers"]
    B --> C["Run each model at<br/>low, medium, high effort"]
    C --> D{"Which configurations<br/>meet the accuracy bar?"}
    D -->|"None"| E["Keep a human in the loop,<br/>or redesign the task"]
    D -->|"Some"| F["Pick the cheapest per month<br/>(volume x tokens x price)"]
    F --> G["Re-test when a new model ships"]
```

![Model choice](images/model_choice_ladder.svg)

API list prices per million tokens (input / output), checked 19 December 2026:

| Model | Input | Output | Note |
|---|---|---|---|
| Claude Haiku 5.5 | $0.10 | $0.50 | $0.50 / $2.50 for prompts over 100K tokens |
| Claude Sonnet 5.5 | $2 | $10 | |
| Claude Opus 5.5 | $4 | $20 | |
| Claude Fable 5.2 | $8 | $40 | |
| Claude Sonnet 5.6 | $2 | $10 | Released 21 December 2026, same price as Sonnet 5.5 |
| Claude Opus 5.6 | $4 | $20 | Released 21 December 2026, same price as Opus 5.5 |

Batch processing is half price. Higher effort means more thinking tokens, so it costs more.

**Re-test when a new model ships, for real:** Opus 5.6 and Sonnet 5.6 came out on 21 December 2026
at the same prices as the 5.5 models. Same price doesn't mean same accuracy on your task, so a route
that runs on a 5.5 model gets its test set re-run before it moves. On the 5.6 models thinking can't
be turned off, so effort is the only control. See [December 2026 updates](December_2026_Updates.md#1-new-models-claude-opus-56-and-sonnet-56-21-december).

**Try it:** Pro Lab P1, then Lab 1. You'll find a task where Opus at low effort is cheaper than Sonnet at high effort.

---

## 7. Claude Code at scale: managed settings

Claude Code reads settings from five scopes. A key at a higher scope wins, lists merge, and IT's
managed settings sit at the top.

```mermaid
flowchart TB
    M["1. Managed (IT): MDM, system file,<br/>or server-managed from the admin console"] --> CL["2. Command line: --settings"]
    CL --> L["3. Project local: .claude/settings.local.json"]
    L --> P["4. Shared project: .claude/settings.json"]
    P --> U["5. User: ~/.claude/settings.json"]
```

The exceptions trainees should know:
- **Permission rules merge** across scopes, and a **deny** from any scope wins over an allow.
  IT can set `allowManagedPermissionRulesOnly` so only managed rules count.
- **`availableModels`** set by IT is applied as is; it doesn't merge with user lists.
- **`maxEffortLevel`**: the lowest cap from any scope applies.
- A few restrictive keys are honored from any scope, for example `disableClaudeAiConnectors: true`.

A developer checks what's in force with `/status`.

**Try it:** Lab 5 (stretch).

---

## 8. Rolling out: four phases

Anthropic's admin playbook splits a rollout into four phases:

```mermaid
flowchart LR
    P1["1. Technical setup<br/>domain, SSO, SCIM,<br/>roles, spend limits"] --> P2["2. Change management<br/>and launch<br/>pilot, champions"]
    P2 --> P3["3. Enablement<br/>and training<br/>by role"]
    P3 --> P4["4. Scaling adoption<br/>analytics, more teams,<br/>quarterly refresh"]
```

A sensible order for the admin steps:

1. Verify the domain.
2. Configure SSO, and test it with a few people.
3. Connect SCIM (or decide on JIT).
4. Create groups and custom roles.
5. Set the org spend limit, then group limits.
6. Set connector policy (start strict).
7. Turn on skill and plugin scanning, and agree who reviews.
8. Deploy Claude Code managed settings to engineering machines.
9. Enforce SSO.
10. Launch a pilot with 2 to 3 champions per team.
11. Review analytics, then widen access.
12. Refresh training every quarter.

Real examples to quote (from Anthropic's customer stories):
- **NBIM** (Norway's $1.7T sovereign wealth fund): a two-week pilot, 600+ users within two months,
  a 50-person AI Ambassador Network, and about 20% weekly time saved.
- **Zapier**: 89% adoption and 800+ internal agents, helped by hackathons.
- **NRI**: halved document review time with Claude in Amazon Bedrock.

**Try it:** the capstone asks you to write this plan for your own organization.

---

## Glossary

| Term | Meaning |
|---|---|
| Built-in role | User, Admin, Owner or Primary Owner in claude.ai |
| Custom role | An Enterprise role you define: capabilities, permissions, connectors, models |
| Ceiling | A limit nothing below it can exceed (org toggle, org spend limit, org connector policy) |
| Connector | A link from Claude to another tool (Drive, Slack, GitHub ...) |
| Shared credential | One service account used for everyone; breaks permission-aware search |
| Effort | How much the model thinks before answering; higher costs more tokens |
| Route | One API task with its own model choice |
| Managed settings | Claude Code settings IT deploys; highest precedence |
| Allowlist | Domains a skill may call without extra review |
| SCIM | Automatic account and group sync from your identity provider |

---

## Checkpoint quiz

1. The org has Cowork turned off. A custom role grants Cowork. Does a member with that role get it?
2. sam has the built-in User role. The org turns on Claude Code. Does sam get it?
3. A member's group limit is $300 and their own limit is $50. What can they spend?
4. Why can two people ask enterprise search the same question and get different answers?
5. A skill passes the built-in scan. Is it safe to publish? Name one thing a scan can't judge.
6. Your task needs 99.9% accuracy and no model reaches it. What do you do?
7. A developer allows `Bash(curl *)` in their user settings; IT's managed settings deny it. What happens?
8. Which identity setting in section 2 can't be undone?

<details>
<summary>Answers</summary>

1. No. The org toggle is the ceiling.
2. Yes. Built-in roles inherit every org feature. That's why many companies give most people a custom role.
3. $50. The member's own limit wins, higher or lower, and the org limit still caps it.
4. Each person signs in to each source with their own account, so they only see what they can already read. (Unless a connector uses one shared credential.)
5. No. The scan "isn't a guarantee". It can't judge whether the access a skill asks for (for example a whole mailbox) is justified, and it doesn't cover MCP servers.
6. Don't pick the "best" model. Keep a human in the loop, or redesign the task.
7. It's denied. A deny rule from any scope wins.
8. Domain claiming. Decide on it deliberately, with legal and IT.

</details>

**Next:** [Part B labs](labs/README.md).
