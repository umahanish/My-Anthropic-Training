# Claude rollout plan: Northwind Logistics (worked example)

*A fictional company, used to show what a strong capstone looks like. All numbers are made up.*

## 1. Goals and scope
- **Why now:** engineering and finance spend hours a week on work Claude handles well, and staff are already using personal accounts we can't govern.
- **Pilot:** about 480 people: Engineering (60), Finance (12, including 2 analysts), IT Admins (3), and everyone else in head office (about 400).
- **Success after 90 days:** 60% of pilot users active weekly; finance month-end close one day shorter; no data incident.

## 2. Identity
- Verify `northwind.example`, then SSO with SAML 2.0 through our identity provider.
- **SCIM**, not JIT: leavers must lose access the day HR closes their record, and groups should follow the directory.
- **Domain claiming: not yet.** It can't be undone; legal will review personal accounts on our domain first.

## 3. Who gets what

| Group | Headcount | Role | Capabilities | Connectors | Admin permissions | Spend limit |
|---|---|---|---|---|---|---|
| Engineering | 60 | Custom `engineering` | Chat, Claude Code, web search | GitHub, Slack: always allow | None | $400 |
| Finance | 12 | Custom `finance` | Chat, enterprise search | Drive, Slack: always allow | Analytics: view | $150 |
| Finance analysts | 2 (also in Finance) | Custom `claude_code_only` | Claude Code | None | None | $150, from Finance |
| IT Admins | 3 | Custom `it_admin` | Chat | None | Billing, Libraries: manage; Identity & Access: view | $100 |
| Everyone else | ~400 | Custom `everyone` | Chat, web search | Drive: always ask | None | $50 |
| CIO, CTO | 2 | Owner / Primary Owner | All org features | Org policy | All | Org limit |

- **Org toggles off for now:** Cowork (we'll pilot it with one team next quarter).
- **Org spend limit:** $30,000 a month. Without it, spend isn't capped.
- **Identity & Access = Can manage:** Owners only. At "manage", IT Admins could turn on Owner access.
- **Why everyone else isn't on the built-in User role:** User inherits every org feature, so they would get Claude Code and enterprise search the day we turned those on for Engineering and Finance.
- **Why the analysts aren't in Engineering:** grants add up, so they would get the GitHub connector too.

The access matrix (`python print_matrix.py`) confirms each line above.

## 4. Data and safety
- **Connectors:** org policy Drive, Slack and GitHub "always allow", Gmail "always ask", everything else blocked until requested.
- **Enterprise search:** Drive (documents) and Slack (chat); email later. Every connector uses each person's own sign-in. A request for an HR wiki connector with one service account was turned down: everyone would see what that account sees, salary bands included.
- **Skills and plugins:** scanning on (Organization settings > Plugins & skills > Policy). IT Admins (Libraries = Can manage) review every Fail with the security team; nobody uses "Allow anyway" alone. Our checklist: endpoints against the allowlist, hidden URLs, `Bash`/`Write`, secrets, scope of connector access. MCP servers aren't scanned, so they go through the same review.
- **Claude Code managed settings,** deployed by MDM to engineering laptops: sign-in with claude.ai in our org only; deny reads of `.env` and `secrets/`; deny `curl`; bypass permissions mode disabled; Opus and Sonnet only; transcripts kept 7 days; minimum version set.

## 5. Models and cost
- **Staff guidance:** start with Opus; if you want it faster, lower the effort before switching model; Sonnet for routine, bounded tasks.
- **API use case:** classify 10,000 inbound shipping enquiries a month into 6 queues. Accuracy bar 95% on a 500-enquiry test set from last quarter. In our test, Haiku 5.5 at medium effort scored 96% and costs under $1 a month at this volume; Sonnet at low effort also passed but costs about 18 times as much per call. We re-test when a new model ships.

## 6. Rollout
1. **Technical setup (weeks 1 to 2):** verify domain → SSO, tested with IT → SCIM → groups and custom roles → org then group spend limits → connector policy → skill scanning and review owners → Claude Code managed settings → enforce SSO.
2. **Launch (week 3):** pilot opens with 2 to 3 champions per team; the CIO announces it with the reason and the rules.
3. **Enablement (weeks 3 to 6):** role-based sessions: engineers (Claude Code and managed settings), finance (enterprise search, checking sources), everyone (good prompts, what not to paste).
4. **Scale (from week 8):** read usage analytics by group, interview champions, then widen to the warehouse offices; training refresh every quarter.

**Risks**
- *Shadow use continues on personal accounts:* domain claiming review with legal, and a clear "use the company account" message.
- *A skill or connector leaks data:* scanning plus human review, no shared-credential connectors, connectors blocked by default.
- *Costs creep:* org and group limits, monthly review of the top spenders with their managers.
