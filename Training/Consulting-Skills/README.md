# Consulting Skills Library: 21 Claude skills for strategy and transformation work

A library of 21 original Claude skills that teach Claude, and your students, the core methods of
strategy consulting: framing a problem, diagnosing a business, shaping and valuing options,
planning delivery, and winning a decision. Each skill is a folder with one `SKILL.md` file that
works in claude.ai on a **Pro plan** and in **Claude Code**.

| You are | Start here |
|---|---|
| A learner | [What skills are and how to install them](00_Start_Here_Skills_Guide.md), then the [student lab](Student_Lab_Guide.md) |
| A trainer | [Trainer guide](TRAINER_GUIDE.md) |
| Building your own skill | [Skill template](lab/template/your-skill-name/SKILL.md) and Lab D in the [student lab](Student_Lab_Guide.md#lab-d-write-and-fix-a-skill-25-min-stretch) |

**Time:** 2 hours core (guide, Labs A to C), plus 25 minutes for the Lab D stretch.
**Accounts:** a Claude **Pro** account. Claude Code is part of Pro. No API key and no paid usage.
**Practice data:** the made-up [Corvane Freight case](case/corvane-freight-case.md). Don't upload
real client or employer data to a personal account.

## Learning objectives

By the end, a learner can:

1. Explain what a skill is, how Claude decides to use one, and why the `description` matters most.
2. Package, upload, turn on and test a custom skill in claude.ai on a Pro plan.
3. Install the same skill in Claude Code and run it with a slash command.
4. Chain three consulting skills on one case and judge the output against each skill's quality checks.
5. Write a new skill that passes the front matter rules, and fix a broken one.

## The 21 skills

Each skill uses well-known consulting methods (issue trees, MECE, SCQA, five forces, 2x2s, NPV,
RACI and so on), asks for missing inputs, labels assumptions, and ends with an output template.

| # | Skill | Stage | What it produces |
|---|---|---|---|
| 01 | [`problem-framing`](skills/problem-framing/SKILL.md) | Frame | Decision-focused key question, MECE issue tree, prioritised hypotheses |
| 02 | [`situation-assessment`](skills/situation-assessment/SKILL.md) | Diagnose | Fact base sorted into facts, estimates and opinions, SWOT, top three issues |
| 03 | [`assumption-audit`](skills/assumption-audit/SKILL.md) | Frame | Assumption register, leap-of-faith tests with kill criteria, pre-mortem |
| 04 | [`market-mapping`](skills/market-mapping/SKILL.md) | Diagnose | Market sized top-down and bottom-up, TAM SAM SOM, segments, five forces |
| 05 | [`competitive-intelligence`](skills/competitive-intelligence/SKILL.md) | Diagnose | Weighted competitor comparison, profiles, likely reactions and signals |
| 06 | [`customer-segmentation`](skills/customer-segmentation/SKILL.md) | Diagnose | Value concentration, rule-based segments, a play per segment |
| 07 | [`profit-pool-analysis`](skills/profit-pool-analysis/SKILL.md) | Diagnose | Revenue versus profit by pool, rich and thin pools, moves |
| 08 | [`strategic-options`](skills/strategic-options/SKILL.md) | Shape strategy | Long list from several lenses, weighted screen, shortlist with "what must be true" |
| 09 | [`pricing-strategy`](skills/pricing-strategy/SKILL.md) | Shape strategy | Cost floor, competitor reference, value ceiling, price waterfall, break-even volume |
| 10 | [`business-case`](skills/business-case/SKILL.md) | Shape strategy | Driver-based cash flows, NPV, payback, scenarios and sensitivity |
| 11 | [`portfolio-review`](skills/portfolio-review/SKILL.md) | Shape strategy | Nine-box grid, invest, hold, fix or exit calls, reallocation |
| 12 | [`operating-model-design`](skills/operating-model-design/SKILL.md) | Plan delivery | Design principles, current versus target on seven elements, RACI |
| 13 | [`initiative-prioritization`](skills/initiative-prioritization/SKILL.md) | Plan delivery | Weighted scoring, value versus effort, sequence within capacity |
| 14 | [`transformation-roadmap`](skills/transformation-roadmap/SKILL.md) | Plan delivery | Waves with gates, workstreams, critical path, governance, change plan |
| 15 | [`risk-mitigation`](skills/risk-mitigation/SKILL.md) | Plan delivery | Risk register, heat map, treatments, owners, early-warning indicators |
| 16 | [`war-gaming`](skills/war-gaming/SKILL.md) | Shape strategy | Player cards, rounds of moves and responses, most robust strategy |
| 17 | [`kpi-architecture`](skills/kpi-architecture/SKILL.md) | Plan delivery | KPI tree, definition cards, balancing measures, review rhythm |
| 18 | [`stakeholder-alignment`](skills/stakeholder-alignment/SKILL.md) | Align and decide | Influence and stance map, engagement sequence, objections and answers |
| 19 | [`narrative-builder`](skills/narrative-builder/SKILL.md) | Align and decide | Governing thought, SCQA, pyramid storyline with action titles |
| 20 | [`decision-memo`](skills/decision-memo/SKILL.md) | Align and decide | One-page memo with recommendation first, options table, decision wording |
| 21 | [`consulting-operating-system`](skills/consulting-operating-system/SKILL.md) | All stages | Runs a whole engagement through the five stages, with an engagement log |

Skill 21 is the conductor: it plans which of the other 20 skills a question needs and runs them in
order. It also shows a skill with a bundled reference file, which Claude reads only when it needs it.

## How the stages fit together

```mermaid
flowchart LR
    F["1. Frame<br/>problem-framing<br/>assumption-audit"] --> D["2. Diagnose<br/>situation-assessment<br/>market-mapping<br/>competitive-intelligence<br/>customer-segmentation<br/>profit-pool-analysis"]
    D --> S["3. Shape strategy<br/>strategic-options<br/>pricing-strategy<br/>business-case<br/>portfolio-review<br/>war-gaming"]
    S --> P["4. Plan delivery<br/>operating-model-design<br/>initiative-prioritization<br/>transformation-roadmap<br/>risk-mitigation<br/>kpi-architecture"]
    P --> A["5. Align and decide<br/>stakeholder-alignment<br/>narrative-builder<br/>decision-memo"]
    OS["21. consulting-operating-system"] -.runs.-> F
```

## Where this fits in the programme

| Module | How to use this library there |
|---|---|
| 2 Claude Platform Mastery | Lab A: upload and use a skill in claude.ai |
| 7 Claude Code & Developer Toolchains | Lab C: project and personal skills, `/skill-name` |
| 8 Agentic Systems & Workflow Architecture | Skill 21 as an example of a workflow that routes to specialist skills |
| 9 Enterprise Integration & Deployment | Use cases by role (strategy, finance, PMO), and the skill review habit from Lab P4 |

## Files

| File | What it is for |
|---|---|
| [`00_Start_Here_Skills_Guide.md`](00_Start_Here_Skills_Guide.md) | What skills are, how they load, how to install them on Pro and in Claude Code |
| [`Student_Lab_Guide.md`](Student_Lab_Guide.md) | Labs A to D, with expected results and a completion checklist |
| [`TRAINER_GUIDE.md`](TRAINER_GUIDE.md) | Timings, talking points, common problems and answers |
| [`skills/`](skills) | The 21 skills, one folder each |
| [`case/corvane-freight-case.md`](case/corvane-freight-case.md) | Fictional case for practice |
| [`lab/`](lab) | Skill template and the broken skill for Lab D |
| [`package_skills.py`](package_skills.py) | Checks front matter and builds an upload ZIP per skill |
| [`run_all_checks.py`](run_all_checks.py) | Trainer pre-flight and CI check for this folder |

## Checking this folder

```bash
python run_all_checks.py        # Windows: py run_all_checks.py
```

Standard library only, no API key. It also runs from `programme/run_all_checks.py` on every pull request.

## Sources

The skill format, upload steps and limits in this folder were checked on **20 December 2026** against:

- Anthropic help center, [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
  and [How to create custom skills](https://support.claude.com/en/articles/12512198-use-custom-skills)
- Claude Code docs, [Skills](https://code.claude.com/docs/en/skills)
- Claude Platform docs, [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Agent Skills specification](https://agentskills.io/specification)

Menus in claude.ai change often. If a button has a different name, look for the nearest match.
