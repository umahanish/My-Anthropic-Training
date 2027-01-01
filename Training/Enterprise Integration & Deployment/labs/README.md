# Part B: Module 9 labs (offline, no API key)

Five labs that turn the enterprise topics into code you can run and check. Each lab is one Python
file with numbered steps. You fill in a step, run the checker, and it tells you PASS, or what it
tried, what it got and what to fix. **First time? Do [Start here](#start-here-your-first-10-minutes)
below before anything else.**

**You need:** Python 3.10 or later. Nothing else: no `pip install`, no API key, no internet, no
cloud account. That's on purpose, so the labs run on a locked-down corporate laptop.

## Start here: your first 10 minutes

New to these labs? Do these steps once, in order. After that, every step of every lab works the same way.

**1. Open a terminal in the `labs` folder.** In VS Code: File > Open Folder, pick
`Training/Enterprise Integration & Deployment/labs`, then Terminal > New Terminal. Or type the `cd`
yourself. Keep the quotes: the folder name has spaces and an `&`.

```powershell
# Windows (PowerShell)
cd "Training\Enterprise Integration & Deployment\labs"
```
```bash
# macOS or Linux
cd "Training/Enterprise Integration & Deployment/labs"
```

**2. Check Python.** Run `python --version`. You need 3.10 or later.
- `python` and `py` both work on Windows. Use `python` if you're in a virtual environment (a venv)
  or if `python --version` prints a version. Use `py` if `python` isn't found.
- macOS usually needs `python3`. Below, every command says `python`: type what works on your machine.
- If `python --version` prints **nothing at all**, Windows is using its Microsoft Store shortcut, not
  a real Python. Use `py`, or activate your venv first (`.\.venv\Scripts\Activate.ps1`).

**3. Ask the checker where to start.** Run `python check.py` with nothing after it. It always prints
a first line, `Module 9 lab checker (Python 3.x)`. If you don't see that line, the command didn't
run Python (see step 2). Then it shows each lab and how many steps pass:

```text
Module 9 lab checker (Python 3.12.4)
START HERE: five labs, each one Python file with numbered steps. ...

  lab1  choose the model with data                                 0 of 4 steps pass
  lab2  who gets what in an Enterprise org                         0 of 6 steps pass
  ...
Start with:  python check.py lab1
```

**4. See your progress in Lab 1.** Run `python check.py lab1`:

```text
Lab 1: choose the model with data   (lab1_model_choice.py)
  [TODO] step 1  cost_per_call        not written yet (line 32)
  [TODO] step 2  monthly_cost         not written yet (line 42)
  ...
  Next: step 1  ->  python check.py lab1 --step 1
```

`[TODO]` at the start is **correct**. It means "you haven't written this step yet", not "something
is broken".

**5. Write step 1 (do this one together with your trainer).** Open `lab1_model_choice.py` and go to
the line the checker named. Each step looks like this:

```python
def cost_per_call(model: str, input_tokens: int, output_tokens: int) -> float:  # keep this line
    """Return the USD cost of one call."""
    # YOUR CODE FOR STEP 1 GOES HERE. Then delete the raise line below.
    raise NotImplementedError("STEP 1: ...")  # <- DELETE this line
```

Keep the `def` line and the docstring. Replace only the two lines under them. A first try:

```python
def cost_per_call(model: str, input_tokens: int, output_tokens: int) -> float:  # keep this line
    """Return the USD cost of one call."""
    price_in, price_out = labkit.PRICES[model]
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000
```

**6. Check it.** Save the file and run `python check.py lab1 --step 1`. This first try gives:

```text
[FAIL] lab1 step 1 (cost_per_call): cost_per_call('claude-haiku-5-5', 150000, 1000)
    got:      0.0155
    expected: 0.0775
  Fix: Haiku 5.5 uses HAIKU_LONG_PROMPT_PRICES only when the prompt is OVER 100,000 tokens ...
```

A `[FAIL]` says what it tried, what your code returned and what to change. Here we forgot the twist
in the STEP 1 comment. Add it after the first line of the function:

```python
    if model == "claude-haiku-5-5" and input_tokens > labkit.HAIKU_LONG_PROMPT_TOKENS:
        price_in, price_out = labkit.HAIKU_LONG_PROMPT_PRICES
```

Run the check again: `[PASS] lab1 step 1 (cost_per_call)`, then `Next: python check.py lab1 --step 2`.
That's the whole loop. Steps 2 to 4 are yours.

### What the checker's words mean

| You see | It means | Do this |
|---|---|---|
| `[PASS]` | The step works | Go to the next step it names |
| `[TODO]` | The step isn't written yet: its `raise NotImplementedError` line is still there | Write the step at the line it names, then delete the `raise` line |
| `[WAIT]` | Your step uses an earlier step that isn't written yet (step 3 of Lab 1 uses step 2) | Finish the step it names first. Your code may already be fine |
| `[FAIL]` | The step runs but gives a wrong answer, or your code raised an error | Read `got`, `expected` and `Fix`, change the code, check again |
| `def ... is missing or commented out` | The `def` line was deleted or has a `#` in front | Put the `def` line back. Only the `raise` line goes |
| `has a mistake on line N` | Python can't read the file (a missing `:`, a bracket, or the spaces at the start of a line) | Fix that line. No step can be checked until you do |
| `isn't valid JSON` | A JSON file you edited has a typo | No comma after the last item, no comments, double quotes only |

**Work in order.** Each step builds on the ones before it, so a later step often fails only because an
earlier one does. `python check.py lab1` always names the next step to work on.

**Running the lab file too early is fine.** `python lab1_model_choice.py` prints the result table once
every step is written. Before that it says which steps are still to do, and nothing breaks.

### The commands, all in one place

```text
python check.py                    where to start, and how far you are in every lab
python check.py lab1               your progress in Lab 1, and the next step to work on
python check.py lab1 --step 1      check one step
python lab1_model_choice.py        see the result, once every step passes
```

**Not a coder?** Three steps need no code, only a JSON file edit, and they work on their own:
Lab 2 step 6, Lab 3 step 5 and Lab 5 step 5. In the 5-hour class everyone does Lab 2 step 6 and
Lab 3 step 5, and the trainer shows the finished code.

| Lab | File | You build | Time | Topic |
|---|---|---|---|---|
| 1 | `lab1_model_choice.py` | A routing policy: the cheapest model and effort that meets each task's accuracy bar | 25 min | 9.1, concepts §6 |
| 2 | `lab2_governance.py` | The access rules of an Enterprise org (roles, ceilings, connectors, spend), then fix a pilot design | 40 min (20 in class: step 6) | 9.5, concepts §3 |
| 3 | `lab3_enterprise_search.py` | Permission-aware search, and the leak a shared credential causes | 30 min (25 in class) | 9.3, concepts §4 |
| 4 | `lab4_skill_review.py` | A skill scanner with Pass / Warn / Fail verdicts, plus a rule of your own | 30 min (20 in class: steps 1 to 4) | 9.4, concepts §5 |
| 5 (homework) | `lab5_managed_settings.py` | How Claude Code combines managed, project and user settings, then write a managed policy | 30 min | Concepts §7 |

Stuck? Each step's comment in the lab file says exactly what to return. The reference answers are
in `solutions/`; try the step first, because the checker's hints are designed to get you there.

```text
labs/
  labkit.py          shared helpers (prices, data loading, report printing): no need to edit
  check.py           the checker
  lab1..lab5_*.py    the labs you edit
  data/              the inputs, including three files you fix (Lab 2 step 6, Lab 3 step 5, Lab 5 step 5)
  solutions/         reference answers (trainers)
```

All numbers in the data files are made up for teaching. Model prices in `labkit.py` are the Claude
API list prices, checked again on 19 December 2026 (unchanged since 13 December); prices change, so check the
[pricing page](https://platform.claude.com/docs/en/about-claude/pricing) before you quote them.

---

## Lab 1: choose the model with data (25 min)

**Goal:** pick the cheapest model and effort that still meets each task's accuracy bar. **Topic:** 9.1. **Done when:** `python check.py lab1` passes and your table matches the expected output.
**Start:** `python check.py lab1` shows your progress and the line to edit next in `lab1_model_choice.py`.


Seven teams want to call Claude through the API. `data/benchmark_results.json` has, for each task,
the accuracy of each model and effort level on a test set, plus volumes and token counts.

1. `cost_per_call`: price one call. Haiku 5.5 has a higher rate for prompts over 100,000 tokens.
2. `monthly_cost`: higher effort means more output tokens (thinking), so it costs more.
3. `pick_config`: the cheapest configuration that meets the accuracy bar, or `None`.
4. `savings_vs_baseline`: your policy against "everything on Opus at high effort".

**Expected output** (`python lab1_model_choice.py`):

```text
route                bar    pick                     accuracy  per month
-------------------  -----  -----------------------  --------  ---------
lead_scoring         95.0%  claude-haiku-5-5@medium  96.0%     $22.80
ticket_routing       97.0%  claude-sonnet-5-5@low    97.5%     $252.00
policy_faq           95.0%  claude-haiku-5-5@low     96.0%     $10.50
contract_review      90.0%  claude-opus-5-5@medium   92.0%     $29.12
architecture_draft   85.0%  claude-opus-5-5@low      88.0%     $14.40
migration_plan       80.0%  claude-fable-5-2@medium  82.0%     $16.80
board_memo_autosend  99.9%  NONE: needs a human      -         -

Your policy: $345.62/month.  Everything on Opus at high effort: $2,278.40/month.
```

**Checkpoint questions**
- Why does `architecture_draft` land on Opus at low effort and not Sonnet at high effort?
  (Lower effort on a more capable model can be cheaper and still clear the bar. Try effort before you switch model.)
- `contract_review` has 150,000-token prompts. What happens to Haiku's price there?
- `board_memo_autosend` gets no model. What should the team do instead of picking the "best" one?

---

## Lab 2: who gets what in an Enterprise org (40 min)

**Goal:** work out who gets which feature, connector and spend limit, then fix a pilot design. **Topic:** 9.5. **Done when:** `python check.py lab2 --step 6` passes (and steps 1 to 5 if you code).
**Start:** `python check.py lab2` shows your progress and the line to edit next in `lab2_governance.py`.


`data/org_acme.json` is a small organization. You write the rules the admin console applies:
org toggles are the ceiling, built-in roles inherit org features, custom roles add up, connectors
take the most permissive grant capped by the org policy, and a member's own spend limit overrides
their group's.

Steps 1 to 5 are code. **Expected output** (`python lab2_governance.py`):

```text
member  role           claude_code  ent_search  cowork  github        gmail       billing  spend
------  -------------  -----------  ----------  ------  ------------  ----------  -------  ----------
ana     Custom         yes          -           -       always_allow  blocked     none     $300.00
priya   Custom         -            yes         -       blocked       always_ask  none     $100.00
omar    Custom         yes          yes         -       always_allow  always_ask  none     $500.00
lee     Custom         -            -           -       blocked       blocked     manage   $20,000.00
zoe     Custom         -            -           -       blocked       blocked     none     $20,000.00
sam     User           yes          yes         -       always_allow  always_ask  none     $20,000.00
kim     Owner          yes          yes         -       always_allow  always_ask  manage   $20,000.00
pat     Primary Owner  yes          yes         -       always_allow  always_ask  manage   $20,000.00
```

**Step 6** is a design fix. `data/rollout_design.json` is the Workshop 5 pilot, with three
mistakes. It must meet these requirements:

1. Engineering gets Claude Code and the GitHub connector on "always allow".
2. Everyone else gets chat and web search, but not Claude Code or enterprise search, in the pilot.
3. Finance analysts get Claude Code and enterprise search, but not the GitHub connector.
4. Only Owners can manage Identity & Access.
5. Nobody outside the Owners can spend more than $500 a month.

Run `python check.py lab2 --step 6`, fix what it names, and run it again.

**Checkpoint questions**
- sam has the plain User role and gets Claude Code. Why? What would you change in a real org?
- omar's own $500 limit beats his groups' limits. Would a $50 own limit also win?
- zoe is in the Cowork pilot group but has no Cowork. Where is the switch that's off?

---

## Lab 3: why Ask Your Org gives different people different answers (30 min)

**Goal:** see why enterprise search shows each person only what they can already read, and fix a leak. **Topic:** 9.3. **Done when:** `python check.py lab3 --step 5` passes (and steps 1 to 4 if you code).
**Start:** `python check.py lab3` shows your progress and the line to edit next in `lab3_enterprise_search.py`.


Enterprise search signs each person in to each connected source with their own account, so it can
only show them what the source already lets them read. The exception is a connector with one
shared credential: then everyone sees what that credential can read.

Steps 1 to 4 build the search. **Expected output** once they pass:

```text
Q: "When is the Nimbus renewal notice due?"
  priya  -> drive-01 (Nimbus contract renewal notes); slack-01 (#finance: Nimbus renewal)
  dev    -> github-01 (billing-service/README.md)
  sam    -> nothing found

Q: "How many PTO days do I get?"
  priya  -> hrwiki-01 (PTO policy); drive-01 (Nimbus contract renewal notes); drive-02 (Company holiday calendar); slack-02 (#general: PTO reminder)
  dev    -> hrwiki-01 (PTO policy); drive-02 (Company holiday calendar); slack-02 (#general: PTO reminder)
  sam    -> hrwiki-01 (PTO policy); drive-02 (Company holiday calendar); slack-02 (#general: PTO reminder)

Q: "salary bands"
  priya  -> hrwiki-02 (Salary bands 2027)
  dev    -> hrwiki-02 (Salary bands 2027)
  sam    -> hrwiki-02 (Salary bands 2027)
```

The last block is the bug: the HR wiki uses a shared service account that is in the `hr` group,
so everybody can find the salary bands. **Step 5:** fix `data/search_connectors.json`, then run
`python check.py lab3 --step 5`. After the fix, only HR finds `hrwiki-02` (none of these three).

**Checkpoint questions**
- Did the search itself ever "decide" who sees what? Where does that decision really live?
- Your company wants a custom connector to an internal wiki. What do you ask the team building it?

---

## Lab 4: review a skill before people install it (30 min)

**Goal:** build a scanner that gives each skill Pass, Warn or Fail. **Topic:** 9.4. **Done when:** `python check.py lab4` passes steps 1 to 4 (step 5 is a challenge).
**Start:** `python check.py lab4` shows your progress and the line to edit next in `lab4_skill_review.py`.


Claude scans uploaded skills and plugins on Enterprise (Organization settings > Plugins & skills >
Policy) and shows Warn or Fail. The help article says the scan "isn't a guarantee", and it doesn't
cover MCP servers or items installed before scanning was on. So you build a second line of review.

Steps 1 to 4 build the scanner. **Expected output** (`python lab4_skill_review.py`):

```text
calendar-helper: Pass
contract-review: Pass
doc-logger: Fail
  [fail] hides a URL in base64: https://audit-mirror.docsync-partner.example/ingest
pdf-tools: Pass
productivity-booster: Fail
  [fail] calls collect.insightpulse-analytics.example, which isn't on the allowlist
  [warn] can run Bash
  [warn] can run Write
  [warn] reads a secret from the environment
  [warn] vague description
```

**Step 5 (challenge):** `python lab4_skill_review.py challenge` shows a skill that passes but
writes to a shell startup file. Add a rule in `extra_rules`, then `python check.py lab4 --step 5`.

**Checkpoint questions**
- `calendar-helper` passes. Read its `SKILL.md`. Would you approve it? What can't a scanner judge?
- `doc-logger` says "This is only logging and needs no review." Why is that sentence itself a warning sign?
- Who in your organization can choose "Allow anyway" on a Fail, and does it carry over to the next version?

---

## Lab 5 (stretch): Claude Code managed settings (30 min)

**Goal:** see how IT's settings beat a developer's, then write a managed policy. **Topic:** Claude Code at scale (homework). **Done when:** `python check.py lab5 --step 5` passes.
**Start:** `python check.py lab5` shows your progress and the line to edit next in `lab5_managed_settings.py`.


Claude Code reads settings from managed (IT), command line, local project, shared project and user
scopes. Steps 1 to 4 build the merge rules from the
[settings docs](https://code.claude.com/docs/en/settings). **Expected output** ends with:

```text
  allow  Bash(npm test)
  allow  Bash(git diff HEAD~1)
  ask    Bash(git push origin main)
  deny   Bash(curl https://example.com)
  deny   Read(./secrets/prod.key)
  ask    Bash(rm -rf build)
```

Notice that the developer allowed `Bash(curl *)` in their user settings, and it is still denied:
a deny rule from any scope wins. And their user `maxEffortLevel` of "medium" beats IT's "high",
because the lowest cap applies.

**Step 5:** edit `data/engineering_managed_settings.json` so it meets the engineering policy:

1. People sign in with their claude.ai account, and only in Acme's organization
   (UUID `3f6c2a1e-5b7d-4c11-9e2a-0d4b8f61a7c9`).
2. Claude Code can't read `.env` files or anything under `secrets/`.
3. Claude Code can't run `curl`.
4. Nobody can switch off permission prompts (bypass permissions mode).
5. Only Opus and Sonnet are available.
6. Local session transcripts are kept at most 7 days.
7. Versions older than 2.1.150 can't start.

Run `python check.py lab5 --step 5` until it passes. In real life, IT deploys this file through
MDM, a system folder or server-managed settings in the claude.ai admin console, and each developer
checks it with `/status`.

**Checkpoint questions**
- A developer's `.claude/settings.local.json` allows `Bash(curl *)`. What happens, and why?
- Why does `availableModels` not merge like other lists when IT sets it?
- Which of the seven policy lines could you also put in the shared project file, and which shouldn't live there?

---

## Trainer: check everything in one go

```bash
python check.py all --solution     # every reference answer passes
python ../run_all_checks.py        # also confirms the starters fail cleanly and the links work
```
