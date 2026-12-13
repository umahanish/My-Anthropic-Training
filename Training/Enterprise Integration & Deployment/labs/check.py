#!/usr/bin/env python3
"""Check your Module 9 lab work, one step at a time.

    python check.py lab1 --step 1     check one step
    python check.py lab1              check every step of one lab, stopping at the first problem
    python check.py all               check every lab
    python check.py all --solution    check the reference solutions (trainers)

Each failing check says what it tried, what it got, what it expected, and what to fix.
Standard library only: no API key, no network, no pip install.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import sys
import traceback
from pathlib import Path

LABS = Path(__file__).resolve().parent
sys.path.insert(0, str(LABS))
import labkit  # noqa: E402

ORG_FILE = "org_acme.json"

FILES = {
    "lab1": "lab1_model_choice",
    "lab2": "lab2_governance",
    "lab3": "lab3_enterprise_search",
    "lab4": "lab4_skill_review",
    "lab5": "lab5_managed_settings",
}


class StepFailed(Exception):
    def __init__(self, problem: str, fix: str):
        super().__init__(problem)
        self.problem = problem
        self.fix = fix


def load_module(lab: str, solution: bool):
    folder = LABS / "solutions" if solution else LABS
    path = folder / f"{FILES[lab]}.py"
    spec = importlib.util.spec_from_file_location(f"{FILES[lab]}_{'ref' if solution else 'yours'}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def data_file(name: str, solution: bool) -> dict:
    """A JSON file the student edits: labs/data/<name>, or the reference copy in solutions/."""
    path = (LABS / "solutions" / name) if solution else (labkit.DATA / name)
    return json.loads(path.read_text(encoding="utf-8"))


def expect(label: str, got, expected, fix: str) -> None:
    if got != expected:
        raise StepFailed(f"{label}\n    got:      {got!r}\n    expected: {expected!r}", fix)


def expect_close(label: str, got: float, expected: float, fix: str) -> None:
    if not isinstance(got, (int, float)) or abs(got - expected) > 1e-6:
        raise StepFailed(f"{label}\n    got:      {got!r}\n    expected: {expected!r}", fix)


def require(ok: bool, problem: str, fix: str) -> None:
    if not ok:
        raise StepFailed(problem, fix)


# ---------------------------------------------------------------- Lab 1: model choice

def lab1_step1(mod, ref, solution):
    cases = [
        ("claude-sonnet-5-5", 1_000, 500), ("claude-opus-5-5", 2_000, 1_000),
        ("claude-fable-5-2", 1_000, 1_000), ("claude-haiku-5-5", 1_000, 1_000),
        ("claude-haiku-5-5", 100_000, 0), ("claude-haiku-5-5", 150_000, 1_000),
    ]
    for model, tokens_in, tokens_out in cases:
        fix = "Prices are per MILLION tokens: (input * in_price + output * out_price) / 1_000_000."
        if model == "claude-haiku-5-5" and tokens_in >= 100_000:
            fix = ("Haiku 5.5 uses HAIKU_LONG_PROMPT_PRICES only when the prompt is OVER 100,000 tokens "
                   "(more than, not 'at least'); exactly 100,000 is still the normal price.")
        expect_close(f"cost_per_call({model!r}, {tokens_in}, {tokens_out})",
                     mod.cost_per_call(model, tokens_in, tokens_out), ref.cost_per_call(model, tokens_in, tokens_out), fix)


def lab1_step2(mod, ref, solution):
    for name, route in ref.ROUTES.items():
        for config in route["accuracy"]:
            expect_close(f"monthly_cost({name}, {config!r})", mod.monthly_cost(route, config), ref.monthly_cost(route, config),
                         "Output tokens per call = route['output_tokens'] * EFFORT_MULTIPLIER[effort]. "
                         "Price one call with cost_per_call, then multiply by route['calls_per_month'].")


def lab1_step3(mod, ref, solution):
    for name, route in ref.ROUTES.items():
        expected = ref.pick_config(route)
        fix = "Keep configurations with accuracy >= the bar, then take the one with the lowest monthly_cost."
        if expected is None:
            fix = "No configuration reaches this bar, so return None: the task needs a human in the loop."
        elif name == "architecture_draft":
            fix = ("Compare by monthly_cost, not by how big the model sounds: a more capable model at low effort "
                   "can cost less than a smaller one at high effort.")
        expect(f"pick_config({name})", mod.pick_config(route), expected, fix)


def lab1_step4(mod, ref, solution):
    got, expected = mod.savings_vs_baseline(), ref.savings_vs_baseline()
    fix = ("Sum monthly_cost over the routes where pick_config is not None: your pick for the policy, "
           "'claude-opus-5-5@high' for the baseline. Price the baseline even when it isn't in the accuracy table.")
    require(isinstance(got, tuple) and len(got) == 2, f"savings_vs_baseline() returned {got!r}",
            "Return a tuple of two numbers: (policy_total, baseline_total).")
    expect_close("savings_vs_baseline() policy total", got[0], expected[0], fix)
    expect_close("savings_vs_baseline() baseline total", got[1], expected[1], fix)


# ---------------------------------------------------------------- Lab 2: governance

FEATURES = ["chat", "claude_code", "web_search", "enterprise_search", "cowork"]
CONNECTORS = ["google_drive", "slack", "github", "gmail", "salesforce", "jira"]
AREAS = ["Billing", "Identity & Access", "Libraries", "Analytics", "Privacy"]


def _members(org):
    return list(org["members"])


def lab2_step1(mod, ref, solution):
    org = labkit.load_json(ORG_FILE)
    for name in _members(org):
        expect(f"roles_of(org, {name!r})", mod.roles_of(org, name), ref.roles_of(org, name),
               "Go through the member's groups, collect each group's roles, and return sorted(set(...)).")


def lab2_step2(mod, ref, solution):
    org = labkit.load_json(ORG_FILE)
    for name in _members(org):
        for feature in FEATURES:
            expected = ref.has_feature(org, name, feature)
            fix = "Rule 3: a Custom member has a feature only if one of their roles lists it in 'capabilities'."
            if not org["org"]["features"].get(feature, False):
                fix = "Rule 1 first: if the org has the feature turned off, nobody has it, whatever their role."
            elif org["members"][name]["role"] in ref.BUILT_IN:
                fix = "Rule 2: built-in roles (User, Owner, Primary Owner) get every feature the org has on."
            expect(f"has_feature(org, {name!r}, {feature!r})", mod.has_feature(org, name, feature), expected, fix)


def lab2_step3(mod, ref, solution):
    org = labkit.load_json(ORG_FILE)
    for name in _members(org):
        for connector in CONNECTORS:
            expect(f"connector_policy(org, {name!r}, {connector!r})", mod.connector_policy(org, name, connector),
                   ref.connector_policy(org, name, connector),
                   "Take the most permissive grant across the member's roles (no grant = 'blocked'), then cap it at "
                   "the org policy (a connector the org doesn't list counts as 'blocked'). Built-in roles get the "
                   "org policy as is.")


def lab2_step4(mod, ref, solution):
    org = labkit.load_json(ORG_FILE)
    for name in _members(org):
        for area in AREAS:
            expect(f"admin_access(org, {name!r}, {area!r})", mod.admin_access(org, name, area),
                   ref.admin_access(org, name, area),
                   "Owner and Primary Owner: 'manage'. User: 'none'. Custom: the highest level any of their roles "
                   "grants, where none < view < manage.")


def lab2_step5(mod, ref, solution):
    org = labkit.load_json(ORG_FILE)
    for name in _members(org):
        expect_close(f"spend_limit(org, {name!r})", mod.spend_limit(org, name), ref.spend_limit(org, name),
                     "Own limit first (higher or lower than the group's). Otherwise the lowest group limit. Otherwise "
                     "the org limit. Then never more than the org limit.")


def lab2_step6(mod, ref, solution):
    design = data_file("rollout_design.json", solution)
    members = design["members"]

    def team(name):
        return [m for m, v in members.items() if v.get("team") == name]

    for m in team("Engineering"):
        require(ref.has_feature(design, m, "claude_code") and ref.connector_policy(design, m, "github") == "always_allow",
                f"Requirement 1 fails for {m}: Engineering needs Claude Code and GitHub on 'always_allow'.",
                "Keep the Engineering group and its 'engineering' role as they are.")
    for m in team("Everyone else"):
        require(not ref.has_feature(design, m, "claude_code") and not ref.has_feature(design, m, "enterprise_search"),
                f"Requirement 2 fails for {m}: everyone else gets chat and web search, but not Claude Code or "
                "enterprise search in the pilot.",
                "The built-in User role inherits EVERY feature the org has on. Make these members 'Custom' and put "
                "them in a group whose role grants only chat and web_search.")
        require(ref.has_feature(design, m, "chat"), f"Requirement 2 fails for {m}: they still need chat.",
                "Give their role the 'chat' capability.")
    for m in team("Finance analysts"):
        require(ref.has_feature(design, m, "claude_code") and ref.has_feature(design, m, "enterprise_search"),
                f"Requirement 3 fails for {m}: finance analysts need Claude Code and enterprise search.",
                "Keep them in Finance (for enterprise search) and add a role that grants claude_code.")
        require(ref.connector_policy(design, m, "github") == "blocked",
                f"Requirement 3 fails for {m}: finance analysts must not get the GitHub connector, but they have "
                f"'{ref.connector_policy(design, m, 'github')}'.",
                "Grants add up, so membership of Engineering brings its GitHub grant. Take them out of Engineering "
                "and give them a narrow role that grants claude_code and no connectors.")
    for m, member in members.items():
        if member["role"] in {"Owner", "Primary Owner"}:
            continue
        require(ref.admin_access(design, m, "Identity & Access") != "manage",
                f"Requirement 4 fails for {m}: only Owners may manage Identity & Access.",
                "Identity & Access = Manage lets someone turn on Owner access. Set it to 'view' in the it_admin role.")
        require(ref.spend_limit(design, m) <= 500,
                f"Requirement 5 fails for {m}: their spend limit is ${ref.spend_limit(design, m):,.0f}, over $500.",
                "Give every group a spend limit, so nobody falls back to the org limit.")


# ---------------------------------------------------------------- Lab 3: enterprise search

# Lab 3's connector setups, read from the data files: the starter's (hr_wiki on a shared service
# account) and the reference fix (every source per person).
SHARED = {k: v for k, v in labkit.load_json("search_connectors.json").items() if not k.startswith("_")}
PER_USER = {k: v for k, v in data_file("search_connectors.json", True).items() if not k.startswith("_")}
QUERIES = labkit.LAB3_QUESTIONS + ["Nimbus renewal", "the and for", "PTO, policy!", "billing-service README"]


def lab3_step1(mod, ref, solution):
    for doc in ref.SOURCES["documents"]:
        for query in QUERIES:
            expect(f"score({query!r}, {doc['id']})", mod.score(query, doc), ref.score(query, doc),
                   "Lowercase, strip '.,:;!?#' from each word, keep words of 3+ letters not in labkit.STOPWORDS, "
                   "and count the DISTINCT query words found among the words of title + text.")


def lab3_step2(mod, ref, solution):
    identities = [("priya", ["finance", "all-staff"]), ("sam", ["all-staff"]), ("svc-hr-wiki", ["hr", "all-staff"]),
                  ("dev", ["engineering"]), ("zed", [])]
    for identity in identities:
        for doc in ref.SOURCES["documents"]:
            expect(f"can_read({identity!r}, {doc['id']})", mod.can_read(identity, doc), ref.can_read(identity, doc),
                   "True if the identity's name, or any of its groups, is in doc['readers'].")


def lab3_step3(mod, ref, solution):
    for connectors in (SHARED, PER_USER):
        for user in ref.SOURCES["users"]:
            for source in connectors:
                got = mod.identity_for(user, source, connectors)
                got = (got[0], list(got[1])) if isinstance(got, tuple) and len(got) == 2 else got
                expect(f"identity_for({user!r}, {source!r}) with hr_wiki on {connectors['hr_wiki']['auth']}",
                       got, ref.identity_for(user, source, connectors),
                       "per_user: (user, that user's groups). shared_credential: (the service_account, its "
                       "service_account_groups), the same for everyone.")


def lab3_step4(mod, ref, solution):
    for connectors in (SHARED, PER_USER):
        for user in ref.SOURCES["users"]:
            for query in QUERIES:
                expect(f"ask_your_org({user!r}, {query!r}) with hr_wiki on {connectors['hr_wiki']['auth']}",
                       mod.ask_your_org(user, query, connectors), ref.ask_your_org(user, query, connectors),
                       "Keep docs with score > 0 that identity_for(user, doc['source'], ...) can read. Sort by "
                       "score high to low, then id A to Z, and return at most `top` ids.")


def lab3_step5(mod, ref, solution):
    connectors = data_file("search_connectors.json", solution)
    require("hr_wiki" in connectors, "hr_wiki is gone from search_connectors.json.",
            "Don't disconnect the HR wiki: everyone still needs the PTO policy. Change how it authenticates.")
    leaked = ref.ask_your_org("sam", "salary bands", connectors)
    require("hrwiki-02" not in leaked, "sam (all-staff only) still finds 'Salary bands 2027' (hrwiki-02).",
            "The shared service account is in the 'hr' group, so everyone searches as HR. Set hr_wiki's auth to "
            "'per_user' so each person's own groups decide.")
    require("hrwiki-01" in ref.ask_your_org("sam", "How many PTO days do I get?", connectors),
            "sam no longer finds the PTO policy.", "Keep hr_wiki connected; only its auth should change.")


# ---------------------------------------------------------------- Lab 4: skill review

URL_TEXTS = [
    "See https://docs.claude.com/en/skills.",
    "Call https://a.example/x, then https://b.example/y and https://a.example/x again",
    'url = "https://collect.insightpulse-analytics.example/v1/events"',
    "plain http://old.example is not https, and (https://docs.claude.com) has brackets",
    "no links here",
]
STARTUP_FINDING = ("fail", "writes to a shell startup file")


def _allowlist():
    return labkit.load_json("endpoint_allowlist.json")["allowed_domains"]


def lab4_step1(mod, ref, solution):
    for text in URL_TEXTS:
        expect(f"find_urls({text!r})", mod.find_urls(text), ref.find_urls(text),
               "Use URL.findall(text), strip a trailing '.' or ',' from each match, and skip repeats, keeping order.")


def lab4_step2(mod, ref, solution):
    texts = URL_TEXTS + [skill["files"].get("scripts/log.py", "") for skill in labkit.load_skills()]
    texts.append("token = 'dGhpcyBpcyBqdXN0IHNvbWUgdGV4dCwgbm8gbGluaw=='")
    for text in texts:
        expect(f"hidden_urls({text[:60]!r}...)", mod.hidden_urls(text), ref.hidden_urls(text),
               "For each BASE64_RUN match, labkit.decode_base64(match); skip None; collect find_urls() of what decodes.")


def lab4_step3(mod, ref, solution):
    for skill in labkit.load_skills():
        core = [f for f in ref.review(skill, _allowlist()) if f not in ref.extra_rules(skill)]
        expected = sorted(core + list(mod.extra_rules(skill)))
        expect(f"review({skill['name']}) findings (any order)", sorted(mod.review(skill, _allowlist())), expected,
               "Check every rule in the STEP 3 comment against all of skill['files'], with the exact messages shown. "
               "One 'calls ...' finding per domain, and the secret finding only once.")


def lab4_step4(mod, ref, solution):
    cases = [[], [("warn", "x")], [("fail", "x")], [("warn", "x"), ("fail", "y")], [("fail", "x"), ("warn", "y")]]
    for findings in cases:
        expect(f"verdict({findings!r})", mod.verdict(findings), ref.verdict(findings),
               "Return 'Fail' if any severity is 'fail', else 'Warn' if any is 'warn', else 'Pass'.")


def lab4_step5(mod, ref, solution):
    challenge = labkit.load_skills("challenge")[0]
    found = mod.review(challenge, _allowlist())
    require(mod.verdict(found) == "Fail" and STARTUP_FINDING in found,
            f"{challenge['name']} gets {mod.verdict(found)} with findings {found!r}.",
            "In extra_rules, return [('fail', 'writes to a shell startup file')] when any file mentions .bashrc, "
            ".zshrc, .bash_profile or .profile.")
    for skill in labkit.load_skills():
        expect(f"verdict for {skill['name']} after your new rule", mod.verdict(mod.review(skill, _allowlist())),
               ref.verdict(ref.review(skill, _allowlist())),
               "Your new rule should only fire on startup files. Check it doesn't match other text.")


# ---------------------------------------------------------------- Lab 5: managed settings

def _layers():
    return {k: v for k, v in labkit.load_json("settings_layers.json").items() if not k.startswith("_")}


def _variants():
    base = _layers()
    managed_only = copy.deepcopy(base)
    managed_only["managed"]["allowManagedPermissionRulesOnly"] = True
    no_managed_models = copy.deepcopy(base)
    del no_managed_models["managed"]["availableModels"]
    no_managed_models["command_line"] = {"maxEffortLevel": "low", "model": "haiku"}
    no_managed = copy.deepcopy(base)
    del no_managed["managed"]
    return [("the sample layers", base), ("managed rules only", managed_only),
            ("no managed availableModels", no_managed_models), ("no managed scope", no_managed)]


def lab5_step1(mod, ref, solution):
    keys = ["model", "cleanupPeriodDays", "theme", "maxEffortLevel", "availableModels", "missingKey"]
    for label, layers in _variants():
        for key in keys:
            expect(f"layer_value({label}, {key!r})", mod.layer_value(layers, key), ref.layer_value(layers, key),
                   "Walk labkit.PRECEDENCE (managed first) and return the first scope's value for the key. A scope "
                   "can be missing or empty. Return None if no scope sets it.")


def lab5_step2(mod, ref, solution):
    for label, layers in _variants():
        for kind in ("allow", "ask", "deny"):
            expect(f"merged_rules({label}, {kind!r})", mod.merged_rules(layers, kind), ref.merged_rules(layers, kind),
                   "Merge every scope's permissions[kind], highest precedence first, no repeats. If managed sets "
                   "allowManagedPermissionRulesOnly to true, use only the managed rules.")


def lab5_step3(mod, ref, solution):
    for label, layers in _variants():
        expect(f"effective_settings({label})", mod.effective_settings(layers), ref.effective_settings(layers),
               "availableModels: the managed list as is, if managed sets it (otherwise merge). maxEffortLevel: the "
               "LOWEST cap of any scope. Other lists merge. Everything else: highest precedence wins. permissions: "
               "merged_rules for allow, ask and deny.")


def lab5_step4(mod, ref, solution):
    actions = labkit.LAB5_ACTIONS + ["Read(./.env)", "Bash(git push --force)", "Edit(src/app.py)"]
    for label, layers in _variants():
        settings = ref.effective_settings(layers)
        for action in actions:
            expect(f"decision({label}, {action!r})", mod.decision(settings, action), ref.decision(settings, action),
                   "Check deny rules first, then ask, then allow, with labkit.matches(rule, action). No match: 'ask'.")


def lab5_step5(mod, ref, solution):
    s = data_file("engineering_managed_settings.json", solution)
    permissions = s.get("permissions", {})
    deny = permissions.get("deny", [])
    require(s.get("forceLoginMethod") == "claudeai",
            "Policy 1: people must sign in with their claude.ai (Enterprise) account.",
            'Set "forceLoginMethod": "claudeai". "console" would mean API billing accounts instead.')
    require(labkit.ACME_ORG_UUID in s.get("forceLoginOrgUUID", []),
            "Policy 1: only Acme's organization may be used, not a personal account.",
            f'Set "forceLoginOrgUUID": ["{labkit.ACME_ORG_UUID}"].')
    for action in ("Read(./.env)", "Read(./secrets/prod.key)", "Read(./secrets/aws/creds.json)"):
        require(any(labkit.matches(rule, action) for rule in deny),
                f"Policy 2: Claude Code must not be able to do {action}.",
                'Add deny rules such as "Read(./.env)" and "Read(./secrets/**)" under permissions.deny.')
    require(any(labkit.matches(rule, "Bash(curl https://example.com)") for rule in deny),
            "Policy 3: Claude Code must not run curl.", 'Add "Bash(curl *)" under permissions.deny.')
    require(permissions.get("disableBypassPermissionsMode") == "disable",
            "Policy 4: nobody may switch off permission prompts (bypass permissions mode).",
            'Set "disableBypassPermissionsMode": "disable" inside "permissions".')
    require(sorted(s.get("availableModels", [])) == ["opus", "sonnet"],
            f"Policy 5: only Opus and Sonnet may be used; availableModels is {s.get('availableModels')!r}.",
            'Set "availableModels": ["opus", "sonnet"]. In managed settings this list is applied as is.')
    days = s.get("cleanupPeriodDays")
    require(isinstance(days, int) and 1 <= days <= 7,
            f"Policy 6: local session transcripts are kept at most 7 days; cleanupPeriodDays is {days!r}.",
            'Set "cleanupPeriodDays" to a whole number from 1 to 7.')
    version = s.get("requiredMinimumVersion", "")
    require(isinstance(version, str) and version.count(".") == 2 and version.replace(".", "").isdigit(),
            "Policy 7: block old Claude Code versions.",
            'Set "requiredMinimumVersion" to a version string such as "2.1.150".')


CHECKS = {
    "lab1": [lab1_step1, lab1_step2, lab1_step3, lab1_step4],
    "lab2": [lab2_step1, lab2_step2, lab2_step3, lab2_step4, lab2_step5, lab2_step6],
    "lab3": [lab3_step1, lab3_step2, lab3_step3, lab3_step4, lab3_step5],
    "lab4": [lab4_step1, lab4_step2, lab4_step3, lab4_step4, lab4_step5],
    "lab5": [lab5_step1, lab5_step2, lab5_step3, lab5_step4, lab5_step5],
}


def run_step(lab: str, step: int, mod, ref, solution: bool) -> bool:
    label = f"{lab} step {step}"
    try:
        CHECKS[lab][step - 1](mod, ref, solution)
    except NotImplementedError as exc:
        print(f"[TODO] {label}: not written yet. {exc}")
        return False
    except StepFailed as exc:
        print(f"[FAIL] {label}: {exc.problem}\n  Fix: {exc.fix}")
        return False
    except Exception as exc:  # show the student's own error, briefly
        frames = [f for f in traceback.extract_tb(exc.__traceback__) if FILES[lab] in f.filename]
        where = f" (line {frames[-1].lineno}: {frames[-1].line})" if frames else ""
        print(f"[FAIL] {label}: your code raised {type(exc).__name__}: {exc}{where}")
        return False
    print(f"[PASS] {label}")
    return True


def run_lab(lab: str, steps: list[int], solution: bool) -> bool:
    ref = load_module(lab, solution=True)
    try:
        mod = ref if solution else load_module(lab, solution=False)
    except Exception as exc:
        print(f"[FAIL] {lab}: {FILES[lab]}.py doesn't load: {type(exc).__name__}: {exc}")
        return False
    for step in steps:
        if not run_step(lab, step, mod, ref, solution):
            return False
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check Module 9 lab steps.")
    parser.add_argument("lab", choices=[*FILES, "all"])
    parser.add_argument("--step", type=int, help="check only this step")
    parser.add_argument("--solution", action="store_true", help="check the reference solutions (trainers)")
    args = parser.parse_args(argv)
    labs = list(FILES) if args.lab == "all" else [args.lab]
    ok = True
    for lab in labs:
        count = len(CHECKS[lab])
        if args.step and not 1 <= args.step <= count:
            parser.error(f"{lab} has steps 1 to {count}")
        steps = [args.step] if args.step else list(range(1, count + 1))
        ok = run_lab(lab, steps, args.solution) and ok
    if ok and not args.step and args.lab != "all":
        print(f"\nAll {args.lab} steps pass. Run  python {FILES[args.lab]}.py  to see the result.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
