# Capstone: a Claude rollout plan for your organization
### Module 9, Part D (60 to 90 minutes, in pairs or groups of 3)

**Brief:** write a two-page rollout plan for Claude in your own organization, or in a realistic one
you know well. A CIO should be able to approve it. It must cover identity, who gets what, data and
safety, model and cost choices, and the rollout itself, and every decision needs a one-line reason.

Use real team names and rough headcounts, but **no real personal data, credentials or confidential
figures** in a training exercise.

## Steps
1. **Map the people (10 min).** List 4 to 6 groups, their headcount and what each needs from Claude.
2. **Design access (20 min).** Fill in the template below. Then write the design in the Lab 2 JSON
   format, with two or three sample members per group, save it in this `capstone/` folder as
   `my_design.json`, and run:
   ```bash
   python print_matrix.py my_design.json
   ```
   Check the matrix against what each group needs. Fix the design until it matches.
3. **Price one API use case (10 min).** Pick one task your systems would send to the API. Use the
   Lab 1 method: volume, tokens, the accuracy bar, and the cheapest model and effort that meets it.
   Without a real test set, say what you'd measure and how.
4. **Plan the rollout (15 min).** Pilot group, champions, success measures, and the admin steps in order.
5. **Present (5 min per group).** Show the access matrix and defend one decision you expect to be challenged.

## Template

```markdown
# Claude rollout plan: <organization>

## 1. Goals and scope
- Why now, in one sentence:
- Pilot group and size:
- What success looks like after 90 days (2 or 3 measures):

## 2. Identity
- Domain verified? SSO protocol and identity provider:
- SCIM or JIT, and why:
- Domain claiming: yes / no, and who signed off (it can't be undone):

## 3. Who gets what
| Group | Headcount | Role (built-in or custom) | Capabilities | Connectors | Admin permissions | Spend limit |
|---|---|---|---|---|---|---|

- Org toggles that stay OFF for now, and why:
- Org spend limit:
- Who holds Identity & Access = Can manage (should be Owners only):

## 4. Data and safety
- Connectors and their org policy (always allow / always ask / blocked):
- Enterprise search: sources, and any custom connector with a shared credential (and why that's acceptable, or how you avoid it):
- Skills and plugins: scanning setting, who can "Allow anyway", and the human review checklist:
- Claude Code managed settings: the 3 to 5 rules you'd enforce first:

## 5. Models and cost
- Apps and Claude Code: default model guidance for staff, and any effort caps:
- One API use case: volume, accuracy bar, chosen model and effort, monthly cost estimate:

## 6. Rollout
- Phase 1 technical setup: the admin steps in order
- Phase 2 launch: pilot, champions per team, communication
- Phase 3 enablement: training by role
- Phase 4 scale: what you'll look at in analytics before widening access
- Risks and how you'll handle them (at least two):
```

## Worked example
[`example_rollout_plan.md`](example_rollout_plan.md) is a filled-in plan for a fictional company,
Northwind Logistics, and [`example_design.json`](example_design.json) is its access design. Run
`python print_matrix.py` to see the matrix it produces. Read it after you've drafted your own, not
before.

## Rubric (20 points; 14 or more is a pass)

| Area | 0 | 2 | 4 |
|---|---|---|---|
| **Identity** | Not covered | SSO named, no lifecycle | SSO, SCIM or JIT with a reason, leavers handled, domain claiming decided deliberately |
| **Who gets what** | Everyone gets everything | Groups listed, but built-in User for most people or overlapping grants nobody noticed | Custom roles that match each group's needs, org ceilings used, Identity & Access kept for Owners, and an access matrix that proves it |
| **Data and safety** | Not covered | Connectors listed | Connector policy per group, the shared-credential risk addressed, a skill review process with named owners, and managed settings for Claude Code |
| **Models and cost** | "Use the best model" | Model per group without reasons | Staff guidance (Opus first, lower effort before downgrading) and one API use case priced with an accuracy bar |
| **Rollout** | "Turn it on for everyone" | A pilot, but no measures | Phased plan with ordered admin steps, champions, success measures and named risks |

**Questions to expect in the presentation:** What happens to a leaver's access on their last day?
Which group could see data it shouldn't, and how did you check? What's your spend if nobody sets a
limit? Who reviews a skill that fails the scan?
