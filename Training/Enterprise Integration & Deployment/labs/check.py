#!/usr/bin/env python3
"""Check your Module 9 lab work, one step at a time.

    python check.py                   where to start, and how far you are in every lab
    python check.py lab1 --step 1     check one step
    python check.py lab1              your progress in one lab, and what to do next
    python check.py all               check every lab
    python check.py all --solution    check the reference solutions (trainers)

Every run prints a line for each step it checks:
    [PASS]  the step works: move on
    [TODO]  the step isn't written yet (its raise NotImplementedError line is still there)
    [WAIT]  the step uses an earlier step that isn't written yet: do that one first
    [FAIL]  the step runs but gives a wrong answer: it says what it tried, what it got, and what to fix
Standard library only: no API key, no network, no pip install.
"""
from __future__ import annotations

import argparse
import ast
import copy
import importlib.util
import inspect
import json
import re
import sys
import textwrap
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


def data_file(name: str, solution: bool) -> dict:
    """A JSON file the student edits: labs/data/<name>, or the reference copy in solutions/."""
    path = (LABS / "solutions" / name) if solution else (labkit.DATA / name)
    return json.loads(path.read_text(encoding="utf-8"))


NONE_HINT = ("\n  Note: your function returned None. That usually means it has no `return` line, or the "
             "`return` sits inside an `if` that didn't run.")


def _mismatch(label: str, got, expected, fix: str) -> StepFailed:
    if got is None and expected is not None:
        fix += NONE_HINT
    return StepFailed(f"{label}\n    got:      {got!r}\n    expected: {expected!r}", fix)


def expect(label: str, got, expected, fix: str) -> None:
    if got != expected:
        raise _mismatch(label, got, expected, fix)


def expect_close(label: str, got: float, expected: float, fix: str) -> None:
    if isinstance(got, bool) or not isinstance(got, (int, float)) or abs(got - expected) > 1e-6:
        raise _mismatch(label, got, expected, fix)


def require(ok: bool, problem: str, fix: str) -> None:
    if not ok:
        raise StepFailed(problem, fix)


# ---------------------------------------------------------------- Lab 1: model choice

def _lab1_step1_fix(mod, model: str, tokens_in: int, tokens_out: int) -> str:
    """A hint that fits the mistake: the long-prompt rule never running, or 'at least' instead of 'over'."""
    if model != "claude-haiku-5-5" or tokens_in < labkit.HAIKU_LONG_PROMPT_TOKENS:
        return "Prices are per MILLION tokens: (input * in_price + output * out_price) / 1_000_000."
    try:
        got = mod.cost_per_call(model, tokens_in, tokens_out)
    except Exception:  # the check itself reports the error
        return "Fix the error first."
    normal_in, normal_out = labkit.PRICES[model]
    long_in, long_out = labkit.HAIKU_LONG_PROMPT_PRICES
    if tokens_in > labkit.HAIKU_LONG_PROMPT_TOKENS and _same(got, (tokens_in * normal_in + tokens_out * normal_out) / 1e6):
        return (f"This is a {tokens_in:,}-token Haiku prompt, so it should use labkit.HAIKU_LONG_PROMPT_PRICES, "
                "but your code used the normal price. Your long-prompt `if` never runs. Is it below the `return` "
                "line? Python stops at `return`, so the `if` must come BEFORE it. Also check the model name and "
                "the `>` test.")
    if tokens_in == labkit.HAIKU_LONG_PROMPT_TOKENS and _same(got, (tokens_in * long_in + tokens_out * long_out) / 1e6):
        return ("Haiku 5.5 uses HAIKU_LONG_PROMPT_PRICES only when the prompt is OVER 100,000 tokens "
                "(more than, not 'at least'); exactly 100,000 is still the normal price. Use > not >=.")
    return ("Haiku 5.5 uses labkit.HAIKU_LONG_PROMPT_PRICES for a prompt over labkit.HAIKU_LONG_PROMPT_TOKENS "
            "(100,000) input tokens. Pick the two prices first, then do the one cost calculation with them.")


def _same(a, b) -> bool:
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(a - b) < 1e-9


def lab1_step1(mod, ref, solution):
    cases = [
        ("claude-sonnet-5-5", 1_000, 500), ("claude-opus-5-5", 2_000, 1_000),
        ("claude-fable-5-2", 1_000, 1_000), ("claude-haiku-5-5", 1_000, 1_000),
        ("claude-haiku-5-5", 100_000, 0), ("claude-haiku-5-5", 150_000, 1_000),
    ]
    for model, tokens_in, tokens_out in cases:
        fix = _lab1_step1_fix(mod, model, tokens_in, tokens_out)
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

# Lab 3's two connector setups, written out here so that a typo in the file you edit for step 5
# can't stop the checker from starting: the starter's (hr_wiki on a shared service account) and the
# reference fix (every source per person).
SHARED_MODE = "shared_credential"  # the name of a connector mode, not a secret
SHARED = {
    "google_drive": {"auth": "per_user"}, "slack": {"auth": "per_user"}, "github": {"auth": "per_user"},
    "hr_wiki": {"auth": SHARED_MODE, "service_account": "svc-hr-wiki",
                "service_account_groups": ["hr", "all-staff"]},
}
PER_USER = {
    "google_drive": {"auth": "per_user"}, "slack": {"auth": "per_user"}, "github": {"auth": "per_user"},
    "hr_wiki": {"auth": "per_user"},
}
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

# What each step asks you to write: a function in the lab file, or ("file", path) for a step where you
# edit a JSON file instead of writing code.
STEPS = {
    "lab1": ["cost_per_call", "monthly_cost", "pick_config", "savings_vs_baseline"],
    "lab2": ["roles_of", "has_feature", "connector_policy", "admin_access", "spend_limit",
             ("file", "data/rollout_design.json")],
    "lab3": ["score", "can_read", "identity_for", "ask_your_org", ("file", "data/search_connectors.json")],
    "lab4": ["find_urls", "hidden_urls", "review", "verdict", "extra_rules"],
    "lab5": ["layer_value", "merged_rules", "effective_settings", "decision",
             ("file", "data/engineering_managed_settings.json")],
}

TITLES = {
    "lab1": "Lab 1: choose the model with data",
    "lab2": "Lab 2: who gets what in an Enterprise org",
    "lab3": "Lab 3: why Ask Your Org gives different people different answers",
    "lab4": "Lab 4: review a skill before people install it",
    "lab5": "Lab 5 (homework): Claude Code managed settings",
}

# A short line shown under a lab's progress list.
NOTES = {
    "lab2": "Not a coder? Step 6 is a JSON edit that works on its own:  python check.py lab2 --step 6",
    "lab3": "Not a coder? Step 5 is a JSON edit that works on its own:  python check.py lab3 --step 5",
    "lab4": "Step 5 is a challenge: do steps 1 to 4 first.",
    "lab5": "Not a coder? Step 5 is a JSON edit that works on its own:  python check.py lab5 --step 5",
}

RAISE_LINE = re.compile(r'raise NotImplementedError\("STEP (\d+)')
JSON_HELP = ("JSON is strict: no comma after the last item, no comments, and double quotes (\") around every "
             "name and text value. The error points at the line just after the problem.")


class Result:
    """What happened when one step was checked."""

    def __init__(self, status: str, summary: str, detail: list[str] | None = None, needs: list[int] | None = None):
        self.status = status      # PASS, TODO, WAIT or FAIL
        self.summary = summary    # one line for the progress list
        self.detail = detail or []
        self.needs = needs or []  # earlier steps this one is waiting on


def lab_file(lab: str, solution: bool = False) -> Path:
    return (LABS / "solutions" if solution else LABS) / f"{FILES[lab]}.py"


def step_name(lab: str, step: int) -> str:
    what = STEPS[lab][step - 1]
    return f"edit {what[1]}" if isinstance(what, tuple) else what


def is_file_step(lab: str, step: int) -> bool:
    return isinstance(STEPS[lab][step - 1], tuple)


def step_of_function(lab: str, name: str) -> int | None:
    for number, what in enumerate(STEPS[lab], start=1):
        if what == name:
            return number
    return None


def line_of(path: Path, pattern: str) -> int | None:
    try:
        for number, text in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if pattern in text:
                return number
    except OSError:
        pass
    return None


def raise_line(lab: str, step: int) -> int | None:
    """The line of STEP n's raise NotImplementedError in the student's file, if it's still there."""
    return line_of(lab_file(lab), f'raise NotImplementedError("STEP {step}')


def def_line(lab: str, step: int) -> int | None:
    return line_of(lab_file(lab), f"def {STEPS[lab][step - 1]}(")


class StudentExited(Exception):
    """The student's code called exit() or sys.exit(). Turned into a normal error so it gets explained."""


def call_student(fn, *args):
    """Run code that may call the student's functions, turning exit() into a StudentExited error."""
    try:
        return fn(*args)
    except SystemExit as exc:
        raise StudentExited(str(exc)) from exc


def load_module(lab: str, solution: bool):
    path = lab_file(lab, solution)
    spec = importlib.util.spec_from_file_location(f"{FILES[lab]}_{'ref' if solution else 'yours'}", path)
    module = importlib.util.module_from_spec(spec)
    call_student(spec.loader.exec_module, module)
    return module


def syntax_problem(name: str, exc: SyntaxError) -> list[str]:
    where = f"line {exc.lineno}" if exc.lineno else "somewhere"
    kind = "The spaces at the start of a line don't line up" if isinstance(exc, IndentationError) else \
        "Python can't read this line"
    lines = [f"{name} has a mistake on {where}: {exc.msg}.",
             f"  {kind}, so no step can be checked until it's fixed."]
    if exc.text:
        lines.append(f"  Line {exc.lineno}:  {exc.text.rstrip()}")
    lines.append("  Usual causes: a missing ':' at the end of a def or if line, a bracket or quote not "
                 "closed, or code inside a function without its 4 spaces at the start.")
    return lines


def load_problem(lab: str, exc: Exception) -> list[str]:
    """Explain, in plain words, why the student's lab file can't be loaded at all."""
    name = f"{FILES[lab]}.py"
    if isinstance(exc, SyntaxError):
        return syntax_problem(name, exc)
    if isinstance(exc, json.JSONDecodeError):
        return [f"A data file isn't valid JSON: {exc.msg} at line {exc.lineno}, column {exc.colno}.", f"  {JSON_HELP}"]
    if isinstance(exc, StudentExited):
        return [f"{name} stopped Python while loading (exit() or sys.exit() outside a function).",
                "  Take that line out: the checker needs to load the file to test it."]
    return [f"{name} doesn't load: {type(exc).__name__}: {exc}",
            f"  Code outside the functions runs as soon as the file loads. Look at what you added outside "
            f"a def in {name}."]


def missing_functions(lab: str, mod) -> list[int]:
    return [n for n, what in enumerate(STEPS[lab], start=1)
            if not isinstance(what, tuple) and not callable(getattr(mod, what, None))]


def missing_def(lab: str, step: int) -> Result:
    name = STEPS[lab][step - 1]
    return Result("FAIL", f"the 'def {name}(' line is missing",
                  [f"[FAIL] {lab} step {step} ({name}): the line  def {name}(...):  is missing or commented out "
                   f"in {FILES[lab]}.py.",
                   "  Fix: put the def line back exactly as it was, with no # in front. Keep the def line and "
                   "the docstring under it; only the  raise NotImplementedError(...)  line should go.",
                   "  (The untouched line is also in the lab file on GitHub, or ask your trainer.)"])


def student_frames(tb, path: Path):
    target = str(path.resolve())
    return [f for f in traceback.extract_tb(tb) if str(Path(f.filename).resolve()) == target]


def step_that_raised(lab: str, step: int, exc: NotImplementedError, frames) -> int:
    """Which step's function raised NotImplementedError: this step's own, or an earlier one it calls."""
    raised_in = step_of_function(lab, frames[-1].name) if frames else None
    if raised_in is None:
        match = re.match(r"STEP (\d+)", str(exc))
        raised_in = int(match.group(1)) if match else step
    return raised_in


def not_written(lab: str, step: int, exc: NotImplementedError, frames, path: Path) -> Result:
    """[TODO] for this step, or [WAIT] when it calls an earlier step that isn't written yet."""
    name = step_name(lab, step)
    raised_in = step_that_raised(lab, step, exc, frames)
    if raised_in != step:
        other = step_name(lab, raised_in)
        return Result("WAIT", f"waiting on step {raised_in} ({other})", [
            f"[WAIT] {lab} step {step} ({name}): this step uses {other} from step {raised_in}, which isn't "
            f"written yet.",
            f"  Your step {step} code may be fine: it can't be checked until the steps it uses work.",
        ], needs=[raised_in])
    hint = re.sub(r"^STEP \d+:\s*", "", str(exc))
    line = raise_line(lab, step) or def_line(lab, step)
    at = f", line {line}" if line else ""
    return Result("TODO", f"not written yet (line {line})" if line else "not written yet", [
        f"[TODO] {lab} step {step} ({name}): not written yet. That's normal before you start this step.",
        f"  Do this: open {path.name}, go to STEP {step}{at}. Write your code above the",
        "           raise NotImplementedError(...) line, then delete that raise line and save.",
        f"  Hint:    {hint}" if hint else "",
        f"  Check:   python check.py {lab} --step {step}",
    ])


def missing_name(lab: str, step: int, exc: NameError) -> Result | None:
    """A step that calls another step's function whose def line is gone."""
    missing = re.search(r"name '(\w+)' is not defined", str(exc))
    gone = step_of_function(lab, missing.group(1)) if missing else None
    if not gone:
        return None
    return Result("WAIT", f"waiting on step {gone}: its def line is missing", [
        f"[WAIT] {lab} step {step} ({step_name(lab, step)}): this step uses {missing.group(1)} (step {gone}), "
        f"but the line  def {missing.group(1)}(...):  is missing or commented out.",
        f"  Fix: put that def line back, then check step {gone} first.",
    ], needs=[gone])


def crashed(lab: str, step: int, exc: Exception, frames, path: Path) -> Result:
    name = step_name(lab, step)
    if isinstance(exc, StudentExited):
        return Result("FAIL", "your code called exit()", [
            f"[FAIL] {lab} step {step} ({name}): your code called exit() or sys.exit(), which stops Python.",
            "  Fix: use  return  to hand back a value; don't stop the program inside a lab function."])
    if isinstance(exc, RecursionError):
        return Result("FAIL", "your function calls itself forever", [
            f"[FAIL] {lab} step {step} ({name}): your function keeps calling itself (RecursionError).",
            "  Fix: a step function should call the EARLIER steps' functions, not its own name."])
    where = f"{path.name} at line {frames[-1].lineno}: {frames[-1].line}" if frames else ""
    return Result("FAIL", f"your code raised {type(exc).__name__}", [
        f"[FAIL] {lab} step {step} ({name}): your code raised {type(exc).__name__}: {exc}",
        f"  Where: {where}" if where else
        "  It happened while the checker called your function; read the message above for a clue.",
        f"  Fix: {error_hint(exc)}"])


def error_hint(exc: Exception) -> str:
    """What the most common Python errors mean, in plain words, with the usual cause."""
    if isinstance(exc, NameError) and not isinstance(exc, AttributeError):
        missing = re.search(r"name '(\w+)' is not defined", str(exc))
        name = missing.group(1) if missing else "that name"
        return (f"NameError means the code uses `{name}` but never set it. Check the spelling matches the line "
                f"where you created it (for example out_tokens vs output_tokens), and that that line comes first.")
    hints = {
        AttributeError: "AttributeError means a value doesn't have the thing you asked for: a misspelled name after "
                        "a dot (labkit.PRICE instead of labkit.PRICES), or .split() on something that isn't text.",
        KeyError: "KeyError means the dict has no such key. Check the spelling and the quotes, and use "
                  ".get(key, default) when the key can be missing.",
        TypeError: "TypeError means a value of the wrong kind: adding text to a number, calling a function with "
                   "too many or too few values, or using None where a number was expected.",
        IndexError: "IndexError means the list is shorter than you thought: the position you asked for isn't there.",
        ValueError: "ValueError means the right kind of value but the wrong content, for example "
                    "a, b = text.split(\"@\") on text with no @ in it.",
        ZeroDivisionError: "ZeroDivisionError means you divided by 0: check for an empty list first.",
    }
    for kind, hint in hints.items():
        if isinstance(exc, kind):
            return hint
    return "read the line above and the error name, change the code, and check again."


def classify(lab: str, step: int, exc: Exception, solution: bool) -> Result:
    """Turn an exception from a step's check into a plain-language result."""
    path = lab_file(lab, solution)
    frames = student_frames(exc.__traceback__, path)
    if isinstance(exc, NotImplementedError):
        return not_written(lab, step, exc, frames, path)
    if isinstance(exc, StepFailed):
        return Result("FAIL", exc.problem.splitlines()[0][:70],
                      [f"[FAIL] {lab} step {step} ({step_name(lab, step)}): {exc.problem}", f"  Fix: {exc.fix}"])
    if isinstance(exc, json.JSONDecodeError):
        what = step_name(lab, step)[5:] if is_file_step(lab, step) else "a data file"
        return Result("FAIL", "the JSON file doesn't parse", [
            f"[FAIL] {lab} step {step}: {what} isn't valid JSON: {exc.msg} at line {exc.lineno}, "
            f"column {exc.colno}.", f"  Fix: {JSON_HELP}"])
    if isinstance(exc, NameError) and not isinstance(exc, AttributeError):
        result = missing_name(lab, step, exc)
        if result:
            return result
    return crashed(lab, step, exc, frames, path)


def code_notes(lab: str, step: int, mod, status: str) -> list[str]:
    """Spot two layout mistakes in the student's own function: code after a return or raise (it never
    runs), and code written while the raise NotImplementedError line is still there."""
    func = getattr(mod, STEPS[lab][step - 1], None) if not is_file_step(lab, step) else None
    try:
        source, first = inspect.getsourcelines(func)
        tree = ast.parse(textwrap.dedent("".join(source)))
    except (TypeError, OSError, SyntaxError):
        return []
    node = tree.body[0]
    body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                                         and isinstance(s.value.value, str))]
    if status == "TODO":
        if len(body) > 1:
            return ["  Note: you've started writing code, but the  raise NotImplementedError(...)  line is still "
                    "there. Python stops at that line, so delete it (and save)."]
        return []
    for block in _blocks(node):
        for i, stmt in enumerate(block[:-1]):
            if isinstance(stmt, (ast.Return, ast.Raise)):
                stop, dead = first + stmt.lineno - 1, first + block[i + 1].lineno - 1
                word = "return" if isinstance(stmt, ast.Return) else "raise"
                return [f"  Note: line {dead} comes after the {word} on line {stop}, so Python never runs it. "
                        f"Move it above the {word}."]
    return []


def _blocks(node):
    """Every list of statements inside a function: its body and the bodies of its if, for, with and try."""
    for child in ast.walk(node):
        for field in ("body", "orelse", "finalbody"):
            block = getattr(child, field, None)
            if isinstance(block, list) and block and isinstance(block[0], ast.stmt):
                yield block
        for handler in getattr(child, "handlers", []):
            yield handler.body


def check_step(lab: str, step: int, mod, ref, solution: bool) -> Result:
    if mod is None and not is_file_step(lab, step):
        return Result("FAIL", "the lab file doesn't load")
    if not is_file_step(lab, step) and step in missing_functions(lab, mod):
        return missing_def(lab, step)
    try:
        call_student(CHECKS[lab][step - 1], mod, ref, solution)
    except Exception as exc:  # every outcome must be explained in plain words, even a crash
        result = classify(lab, step, exc, solution)
        if result.status in ("TODO", "FAIL"):
            result.detail.extend(code_notes(lab, step, mod, result.status))
        return result
    return Result("PASS", "passes", [f"[PASS] {lab} step {step} ({step_name(lab, step)})"])


def load(lab: str, solution: bool):
    """Load the reference and the student's module. Returns (mod, ref, problem lines or None)."""
    ref = load_module(lab, solution=True)
    if solution:
        return ref, ref, None
    try:
        return load_module(lab, solution=False), ref, None
    except Exception as exc:  # a file that doesn't load gets a plain explanation, not a traceback
        return None, ref, load_problem(lab, exc)


def run_all_steps(lab: str, solution: bool):
    mod, ref, problem = load(lab, solution)
    results = [check_step(lab, n, mod, ref, solution) for n in range(1, len(CHECKS[lab]) + 1)]
    return results, problem


def next_command(lab: str, step: int) -> str:
    return f"python check.py {lab} --step {step}"


def print_steps(lab: str, results: list[Result]) -> None:
    width = max(len(step_name(lab, n)) for n in range(1, len(results) + 1))
    for n, r in enumerate(results, start=1):
        summary = "" if r.status == "PASS" else r.summary
        print(f"  [{r.status}] step {n}  {step_name(lab, n).ljust(width)}  {summary}".rstrip())


def print_next(lab: str, results: list[Result], detail: bool) -> None:
    """The next step to work on: the first one not passing, or the earlier step it waits on."""
    first = next(n for n, r in enumerate(results, start=1) if r.status != "PASS")
    first = min(results[first - 1].needs or [first])
    if detail:
        print("\n  Next step to work on:")
        print("\n".join(f"  {line}" for line in results[first - 1].detail if line))
        if any(r.status == "FAIL" for r in results[first:]):
            print("  Work in order: a later step often fails only because an earlier one does.")
    print(f"  Next: step {first}  ->  {next_command(lab, first)}")
    if lab in NOTES:
        print(f"  {NOTES[lab]}")


def print_board(lab: str, results: list[Result], problem: list[str] | None, detail: bool,
                solution: bool = False) -> None:
    passed = sum(r.status == "PASS" for r in results)
    print(f"\n{TITLES[lab]}   ({FILES[lab]}.py)")
    if problem:
        print("\n".join(f"  {line}" if i else f"  [FAIL] {line}" for i, line in enumerate(problem)))
    print_steps(lab, results)
    print(f"  {passed} of {len(results)} steps pass.")
    if passed < len(results):
        print_next(lab, results, detail and not problem)
        return
    script = f"{'solutions/' if solution else ''}{FILES[lab]}.py"
    extra = f"  (and: python {script} challenge)" if lab == "lab4" else ""
    print(f"  Done. See the result:  python {script}{extra}")


def print_earlier(lab: str, step: int, mod, ref, solution: bool) -> bool:
    """Say which earlier steps aren't passing yet. Returns True if there were any."""
    earlier = [(n, check_step(lab, n, mod, ref, solution).status) for n in range(1, step)
               if not is_file_step(lab, n)]
    todo = [n for n, status in earlier if status != "PASS"]
    if todo:
        print("  Earlier steps: " + ", ".join(f"step {n} {status}" for n, status in earlier) + ".")
        print(f"  Do the steps in order. Next:  {next_command(lab, todo[0])}")
    return bool(todo)


def print_single(lab: str, step: int, solution: bool) -> bool:
    mod, ref, problem = load(lab, solution)
    if problem and not is_file_step(lab, step):
        print(f"[FAIL] {lab} step {step}: " + "\n".join(problem))
        return False
    result = check_step(lab, step, mod, ref, solution)
    print("\n".join(line for line in result.detail or [f"[{result.status}] {lab} step {step}: {result.summary}"]
                    if line))
    passed = result.status == "PASS"
    if step > 1 and not is_file_step(lab, step) and print_earlier(lab, step, mod, ref, solution):
        return passed
    if passed:
        print(f"  Next: {next_command(lab, step + 1)}" if step < len(CHECKS[lab]) else
              f"  That was the last step. Check the whole lab:  python check.py {lab}")
    return passed


def start_here() -> int:
    print("START HERE: five labs, each one Python file with numbered steps. You write one step, run the")
    print("checker, and it says [PASS], [TODO] (not written yet), [WAIT] (needs an earlier step) or [FAIL].\n")
    first_open = None
    for lab in FILES:
        results, problem = run_all_steps(lab, solution=False)
        passed = sum(r.status == "PASS" for r in results)
        state = "cannot load, see  python check.py " + lab if problem else f"{passed} of {len(results)} steps pass"
        print(f"  {lab}  {TITLES[lab].split(': ', 1)[1].ljust(58)} {state}")
        if first_open is None and (problem or passed < len(results)):
            first_open = lab
    if first_open is None:
        print("\nEvery lab passes. Well done.")
        return 0
    print(f"\nStart with:  python check.py {first_open}")
    print("It shows your progress and exactly which line to edit next. More: labs/README.md, 'Start here'.")
    return 1


def run_one_lab(lab: str, args) -> bool:
    if args.step:
        return print_single(lab, args.step, args.solution)
    results, problem = run_all_steps(lab, args.solution)
    print_board(lab, results, problem, detail=args.lab != "all", solution=args.solution)
    return not problem and all(r.status == "PASS" for r in results)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # never crash on a character the console can't show
    parser = argparse.ArgumentParser(
        description="Check Module 9 lab steps. Run with no arguments to see where to start.",
        epilog="Examples:  python check.py lab1 --step 1     python check.py lab1     python check.py all")
    parser.add_argument("lab", nargs="?", choices=[*FILES, "all"], help="lab1 ... lab5, or all")
    parser.add_argument("--step", type=int, help="check only this step")
    parser.add_argument("--solution", action="store_true", help="check the reference solutions (trainers)")
    args = parser.parse_args(argv)
    print(f"Module 9 lab checker (Python {sys.version.split()[0]})", flush=True)
    if args.lab is None:
        if args.step:
            parser.error("say which lab, for example:  python check.py lab1 --step 1")
        return start_here()
    labs = list(FILES) if args.lab == "all" else [args.lab]
    for lab in labs:
        if args.step and not 1 <= args.step <= len(CHECKS[lab]):
            parser.error(f"{lab} has steps 1 to {len(CHECKS[lab])}")
    ok = all([run_one_lab(lab, args) for lab in labs])
    if args.lab == "all" and not args.step:
        print("\nAll labs pass." if ok else "\nRun  python check.py labN  for the next step of a lab.")
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nStopped (Ctrl+C).")
        sys.exit(130)
