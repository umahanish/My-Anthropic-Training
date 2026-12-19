# Module 9 cheat sheet: Claude in the enterprise

Checked 13 December 2026; Pro facts and prices checked again 19 December 2026. Admin consoles
change: confirm in the help center before you rely on it.

## Pro versus Team and Enterprise
| | Pro (personal) | Team / Enterprise |
|---|---|---|
| Models | Opus, Sonnet, Haiku; Fable via paid usage credits | Admins can limit models and cap effort per role (Enterprise) |
| Knowledge | Projects, connectors (mirror your own permissions) | Plus enterprise search ("Ask Your Org") |
| Skills | Upload your own; **no scan, you review** | Org-wide skills; scanning on Enterprise |
| Sharing | Chat = public link; Projects can't be shared | Org-only by default; Projects Can view / Can edit |
| Admin | None | SSO, roles, groups, spend limits, audit (Enterprise) |

## Three surfaces, three admin homes
| Surface | Managed in | Main controls |
|---|---|---|
| Claude apps (Team, Enterprise) | claude.ai Organization settings | Roles, groups, feature toggles, connectors, skills policy, spend |
| Claude Code | Managed settings (MDM, system file, server-managed) | Models, permission rules, sign-in, minimum version |
| Claude API | Console workspaces | Console roles, API keys, limits |

## Identity
- Verify the domain, then SSO (SAML 2.0 or OIDC), then SCIM (recommended) or JIT.
- Domain claiming is optional and **irreversible**.

## Roles
- claude.ai built-in: **User, Admin, Owner, Primary Owner**. Enterprise adds **custom roles** on groups.
- Custom role tabs: Capabilities · Permissions (No access / Can view / Can manage) · Connectors (Always allow / Always ask / Blocked / Custom) · Models.
- Console roles are separate: User, Claude Code User, Developer, Billing, Admin; workspace role Workspace Limited Developer.

## Who gets what (Lab 2)
1. Org toggle = ceiling.
2. Built-in roles inherit every org feature. Custom roles don't.
3. Custom grants add up (union).
4. Connector = most permissive grant, capped by the org policy.
5. Own spend limit beats group limit (up or down); org limit caps all; no limit = uncapped.
- Identity & Access = Can manage can turn on Owner access. Keep it for Owners.

## Enterprise search (Lab 3)
- "Ask Your Org", Team and Enterprise. Owner connects a docs source and a chat source (email recommended).
- Each person signs in to each connector: results are permission-aware.
- A shared credential = everyone sees what that account sees.
- Not on mobile. Queries count toward usage.

## Skills and plugins (Lab 4)
- Organization settings > Plugins & skills > Policy. On by default for orgs with no earlier choice (before 2 Oct 2026).
- Warn = banner. Fail = blocked. "Allow anyway": Owners, Primary Owners, Libraries = Can manage; per version.
- Not covered: MCP servers, items installed before scanning, skills saved before 13 Nov 2026, CMEK / ZDR / HIPAA orgs. "Isn't a guarantee."
- Human review: unknown or hidden endpoints, `Bash`/`Write`, secrets, vague descriptions, wide connector access.

## Models (Lab 1)
- Apps and Claude Code: start with Opus, lower effort before downgrading, Sonnet for bounded tasks, Fable to escalate.
- API, $ per million tokens (in / out): Haiku 5.5 0.10 / 0.50 (0.50 / 2.50 over 100K-token prompts) · Sonnet 5.5 2 / 10 · Opus 5.5 4 / 20 · Fable 5.2 8 / 40. Batch: half price.
- Pick the cheapest model **and effort** that meets the accuracy bar. None meets it? Human in the loop.

## Claude Code managed settings (Lab 5)
- Precedence: managed > `--settings` > `.claude/settings.local.json` > `.claude/settings.json` > `~/.claude/settings.json`.
- Lists merge. Deny from any scope wins. `allowManagedPermissionRulesOnly` = only IT's rules.
- Managed `availableModels` is used as is. Lowest `maxEffortLevel` wins.
- Check with `/status`.

```json
{
  "forceLoginMethod": "claudeai",
  "forceLoginOrgUUID": ["<your org UUID>"],
  "availableModels": ["opus", "sonnet"],
  "cleanupPeriodDays": 7,
  "requiredMinimumVersion": "2.1.150",
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)", "Bash(curl *)"],
    "disableBypassPermissionsMode": "disable"
  }
}
```

## Rollout: four phases
Technical setup → change management and launch → enablement and training → scaling adoption.
Pilot first, 2 to 3 champions per team, read analytics, refresh training quarterly.
