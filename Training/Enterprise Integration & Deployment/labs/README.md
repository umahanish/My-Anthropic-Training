# Part B: Module 9 labs (offline, no API key)

Five labs that turn the enterprise topics into code you can run and check. Each lab is one Python
file with numbered steps. You fill in a step, run the checker, and it tells you PASS, or what it
tried, what it got and what to fix. **First time? Do [Start here](#start-here-your-first-10-minutes)
below before anything else.**

**Jump to:** [Start here](#start-here-your-first-10-minutes) ·
[Lab 1 steps](#lab-1-step-by-step) · [Lab 2 steps](#lab-2-step-by-step) ·
[Lab 3 steps](#lab-3-step-by-step) · [Lab 4 steps](#lab-4-step-by-step) ·
[Lab 5 steps](#lab-5-step-by-step). Each step has the finished code to copy and paste, what each
line does, the command that checks it, and the mistakes people make most. New to Python? Read
[Python you need for these labs](#python-you-need-for-these-labs-5-minutes) first.

## Python you need for these labs (5 minutes)

You don't need to write Python from memory. Every step below has the finished code to paste. What you
learn is in reading that code and the checker's answer. This is all the Python you need to read it.

- **Indentation is 4 spaces, and it matters.** Lines inside a function, an `if` or a `for` start 4
  spaces further in than the line above them. When you paste, keep the spaces exactly as they are.
- **`def name(...):` starts a function.** The name and the things in brackets must stay as they are,
  because the checker calls the function by that name. The indented lines under it are the function's body.
- **`"""..."""` right under a `def` is a docstring:** a comment that says what the function does.
- **`return value` hands the answer back and ends the function.** Anything below a `return` in the same
  block never runs.
- **`if condition:`** runs the indented lines under it only when the condition is true. `and`, `or` and
  `not` combine conditions. `==` compares; a single `=` stores a value in a name.
- **`for item in things:`** runs the indented lines once for each item.
- **A list** is `[1, 2, 3]`; `things.append(x)` adds to it. **A dict** is `{"name": "ana", "role": "Custom"}`;
  `member["role"]` reads one value, and `member.get("groups", [])` reads it or gives `[]` if it's missing.
- **`#` starts a comment.** Python ignores the rest of the line, so a `#` in front of a `def` line hides the
  whole function from the checker.
- **`raise NotImplementedError(...)`** is the placeholder in every step. It stops the function on purpose.
  The finished code replaces it.

**How to read a `[FAIL]`:** the first line names the step and what the checker tried, for example
`cost_per_call('claude-haiku-5-5', 150000, 1000)`. `got:` is what your code returned; `expected:` is the
right answer; `Fix:` says what to change. An error comes with the line number in your file where it
happened. The ones you'll meet most:

- `NameError`: a name used but never set. Usually a spelling difference, such as `out_tokens` on one line and
  `output_tokens` on another. Use one spelling everywhere.
- `KeyError`: a dict key that isn't there. Check the spelling and the quotes.
- `AttributeError`: a misspelled name after a dot, such as `labkit.PRICE` instead of `labkit.PRICES`.
- `TypeError`: a value of the wrong kind, such as adding text to a number.
- `IndentationError` or `SyntaxError`: Python can't read the file: spaces at the start of a line that don't
  line up, or a missing `:` or bracket. The checker names the line.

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
  [TODO] step 1  cost_per_call        not written yet (line 37)
  [TODO] step 2  monthly_cost         not written yet (line 47)
  ...
  Next: step 1  ->  python check.py lab1 --step 1
```

`[TODO]` at the start is **correct**. It means "you haven't written this step yet", not "something
is broken".

**5. Write step 1 (do this one together with your trainer).** Open `lab1_model_choice.py` and go to
the line the checker named: function `cost_per_call`, lines 34 to 37 in the untouched file. It looks like this:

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
in the STEP 1 comment: a long Haiku prompt has its own price. The new `if` goes **between** the price
line and the `return`, because Python stops at `return` and never runs anything below it. The whole
function now reads:

```python
def cost_per_call(model: str, input_tokens: int, output_tokens: int) -> float:  # keep this line
    """Return the USD cost of one call."""
    price_in, price_out = labkit.PRICES[model]
    if model == "claude-haiku-5-5" and input_tokens > labkit.HAIKU_LONG_PROMPT_TOKENS:
        price_in, price_out = labkit.HAIKU_LONG_PROMPT_PRICES
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000
```

Run the check again: `[PASS] lab1 step 1 (cost_per_call)`, then `Next: python check.py lab1 --step 2`.
That's the whole loop. For steps 2 to 4, [Lab 1, step by step](#lab-1-step-by-step) has the finished code
to paste, what each line does, the command, and the mistakes people make most.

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
| `Note: line N comes after the return` | Code below a `return` never runs | Move that line above the `return` |
| `Note: ... the raise NotImplementedError(...) line is still there` | You wrote code but didn't delete the `raise` line | Delete the `raise` line and save |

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

### Lab 1, step by step

Line numbers below are for the untouched file. They move down as you write earlier steps, so `python check.py lab1` always prints the current line for the next step.

Work in `lab1_model_choice.py`. For each step: paste the finished code (or try your own first), save, then run its
check. Read the code and the explanation under it: that's the learning, not typing Python from memory.

#### Step 1: `cost_per_call`, the price of one API call

- **What it returns:** the dollar cost of one call to `model` with `input_tokens` in and `output_tokens` out.
- **Copy and paste:** in `lab1_model_choice.py`, select the whole `cost_per_call` function, from the line
  `def cost_per_call(` down to its `raise NotImplementedError(...)` line (lines 34 to 37 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab1 step 1 -->
```python
def cost_per_call(model: str, input_tokens: int, output_tokens: int) -> float:
    """Return the USD cost of one call."""
    price_in, price_out = labkit.PRICES[model]
    if model == "claude-haiku-5-5" and input_tokens > labkit.HAIKU_LONG_PROMPT_TOKENS:
        price_in, price_out = labkit.HAIKU_LONG_PROMPT_PRICES
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000
```

- **What each line does:**
  - `price_in, price_out = labkit.PRICES[model]` looks up the model's two prices (per million tokens) and puts them in two names at once.
  - `if model == ... and input_tokens > ...:` is true only for a Haiku prompt over 100,000 tokens.
  - The indented line under the `if` swaps in the long-prompt prices. It runs only when the `if` is true.
  - `return ...` works out the cost and hands it back. It comes last, because nothing after a `return` runs.
- **Check:** `python check.py lab1 --step 1`. You want `[PASS] lab1 step 1 (cost_per_call)`.
- **Common mistakes:**
  - The Haiku `if` is below the `return`, so a 150,000-token Haiku prompt gets the normal price. The checker
    says "your long-prompt `if` never runs". Move the `if` above the `return`.
  - `>=` instead of `>`: exactly 100,000 tokens is still the normal price.
  - Forgetting to divide by 1,000,000 (the answer is a million times too big).
  - Putting `#` in front of the `def` line. Keep the `def` line; only the `raise` line goes.

#### Step 2: `monthly_cost`, one route for a month

- **What it returns:** the dollar cost per month of running `route` on `config`, where `config` looks like
  `"claude-haiku-5-5@medium"`.
- **Copy and paste:** in `lab1_model_choice.py`, select the whole `monthly_cost` function, from the line
  `def monthly_cost(` down to its `raise NotImplementedError(...)` line (lines 44 to 47 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab1 step 2 -->
```python
def monthly_cost(route: dict, config: str) -> float:
    """Return the USD cost per month of running this route on this configuration."""
    model, effort = config.split("@")
    output_tokens = route["output_tokens"] * EFFORT_MULTIPLIER[effort]
    one_call = cost_per_call(model, route["input_tokens"], output_tokens)
    return one_call * route["calls_per_month"]
```

- **What each line does:**
  - `config.split("@")` cuts `"claude-haiku-5-5@medium"` into `"claude-haiku-5-5"` and `"medium"`.
  - `output_tokens = ...` makes the answer longer for higher effort (the multiplier comes from the data file).
  - `one_call = cost_per_call(...)` reuses your step 1 function to price one call.
  - `return one_call * route["calls_per_month"]` gives the cost for the whole month.
- **Check:** `python check.py lab1 --step 2`. You want `[PASS] lab1 step 2 (monthly_cost)`.
- **Common mistakes:**
  - Using `route["output_tokens"]` without the effort multiplier.
  - Forgetting `calls_per_month` (the answer is the price of one call).
  - Passing the whole `config` to `cost_per_call`: it wants the model name only, the part before `@`.

#### Step 3: `pick_config`, the routing rule

- **What it returns:** the cheapest configuration that meets the route's accuracy bar, as a string like
  `"claude-opus-5-5@low"`, or `None` if nothing meets the bar.
- **Copy and paste:** in `lab1_model_choice.py`, select the whole `pick_config` function, from the line
  `def pick_config(` down to its `raise NotImplementedError(...)` line (lines 54 to 57 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab1 step 3 -->
```python
def pick_config(route: dict) -> str | None:
    """Return the cheapest configuration that meets the bar, or None."""
    good_enough = []
    for config, accuracy in route["accuracy"].items():
        if accuracy >= route["accuracy_bar"]:
            good_enough.append(config)
    if not good_enough:
        return None
    return min(good_enough, key=lambda config: (monthly_cost(route, config), -route["accuracy"][config]))
```

- **What each line does:**
  - `good_enough = []` starts an empty list.
  - The `for` line walks through every configuration and its accuracy; the `if` keeps the ones that meet the bar.
  - `if not good_enough: return None` says "no configuration is good enough", so a person must stay in the loop.
  - `min(..., key=...)` picks the configuration with the lowest monthly cost; the `-accuracy` part breaks a tie in favour of the more accurate one.
- **Check:** `python check.py lab1 --step 3`. You want `[PASS] lab1 step 3 (pick_config)`. If you see
  `[WAIT]`, step 2 isn't written yet: do it first.
- **Common mistakes:**
  - Choosing by how big the model sounds instead of by `monthly_cost`. `architecture_draft` should land on
    Opus at low effort, which is cheaper than Sonnet at high effort.
  - `>` instead of `>=` for the bar.
  - Returning the cost, or the accuracy, instead of the configuration string.

#### Step 4: `savings_vs_baseline`, the number for your CFO

- **What it returns:** two numbers, `(policy_total, baseline_total)`, in dollars per month.
- **Copy and paste:** in `lab1_model_choice.py`, select the whole `savings_vs_baseline` function, from the line
  `def savings_vs_baseline(` down to its `raise NotImplementedError(...)` line (lines 64 to 67 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab1 step 4 -->
```python
def savings_vs_baseline(baseline: str = "claude-opus-5-5@high") -> tuple[float, float]:
    """Return (monthly cost with your policy, monthly cost if every route used the baseline)."""
    policy_total = 0.0
    baseline_total = 0.0
    for route in ROUTES.values():
        pick = pick_config(route)
        if pick is None:
            continue
        policy_total += monthly_cost(route, pick)
        baseline_total += monthly_cost(route, baseline)
    return policy_total, baseline_total
```

- **What each line does:**
  - The two totals start at 0.
  - The `for` loop goes through all seven routes.
  - `if pick is None: continue` skips a route that no model can serve (it goes to the next route).
  - `+=` adds this route's cost to each total: your pick, and Opus at high effort.
  - `return policy_total, baseline_total` hands back both numbers together.
- **Check:** `python check.py lab1 --step 4`, then `python check.py lab1` (all four should pass), then
  `python lab1_model_choice.py` to see the table below.
- **Common mistakes:**
  - Counting `board_memo_autosend` in the baseline total. Skip it in both totals.
  - Looking the baseline up in `route["accuracy"]`. You don't need its accuracy: price it with `monthly_cost`.
  - Returning a list or one number. Return `(policy_total, baseline_total)`.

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

### Lab 2, step by step

Line numbers below are for the untouched file. They move down as you write earlier steps, so `python check.py lab2` always prints the current line for the next step.

For each step: paste the finished code (or try your own first), save, then run its check. Read the
explanation under the code: that's the learning, not typing Python from memory.

Work in `lab2_governance.py`, with `data/org_acme.json` open beside it. In that file, `org["org"]` holds the
org toggles, connector policies and spend limit; `org["roles"]`, `org["groups"]` and `org["members"]` hold
the rest. Built-in roles are `User`, `Owner` and `Primary Owner`; everyone else has role `Custom`.

#### Step 1: `roles_of`, a member's custom roles

- **What it returns:** a sorted list of role names, with no repeats.
- **Copy and paste:** in `lab2_governance.py`, select the whole `roles_of` function, from the line
  `def roles_of(` down to its `raise NotImplementedError(...)` line (lines 37 to 39 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab2 step 1 -->
```python
def roles_of(org: dict, name: str) -> list[str]:
    member = org["members"][name]
    roles = set()
    for group in member.get("groups", []):
        for role in org["groups"][group]["roles"]:
            roles.add(role)
    return sorted(roles)
```

- **What each line does:**
  - `member = ...` finds this person in the org file.
  - `roles = set()` starts an empty set: a set keeps each role only once.
  - `member.get("groups", [])` gives the person's groups, or an empty list if they have none.
  - The inner `for` adds every role of every group.
  - `sorted(roles)` turns the set into a list in A-to-Z order.
- **Check:** `python check.py lab2 --step 1`.
- **Common mistakes:** duplicates when two groups share a role (use a set, then `sorted`); a `KeyError` for a
  built-in member who has no `"groups"` key (use `.get("groups", [])`).

#### Step 2: `has_feature`, can this member use a feature?

- **What it returns:** `True` or `False`, for a feature such as `"claude_code"`.
- **Copy and paste:** in `lab2_governance.py`, select the whole `has_feature` function, from the line
  `def has_feature(` down to its `raise NotImplementedError(...)` line (lines 44 to 46 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab2 step 2 -->
```python
def has_feature(org: dict, name: str, feature: str) -> bool:
    if not org["org"]["features"].get(feature, False):
        return False
    if org["members"][name]["role"] in BUILT_IN:
        return True
    for role in roles_of(org, name):
        if feature in org["roles"][role]["capabilities"]:
            return True
    return False
```

- **What each line does:**
  - Rule 1: if the org has the feature off, the answer is `False` for everyone.
  - Rule 2: a built-in role (User, Owner, Primary Owner) gets every feature the org has on.
  - Rule 3: for a Custom member, the loop checks each of their roles; one role with the feature is enough.
  - The last `return False` runs only when no role had it.
- **Check:** `python check.py lab2 --step 2`.
- **Common mistakes:** checking custom roles for built-in members (they have none, so they'd get nothing);
  skipping the org ceiling, so `cowork` shows up for people although the org has it off.

#### Step 3: `connector_policy`, which connector rule applies

- **What it returns:** `"blocked"`, `"always_ask"` or `"always_allow"`.
- **Copy and paste:** in `lab2_governance.py`, select the whole `connector_policy` function, from the line
  `def connector_policy(` down to its `raise NotImplementedError(...)` line (lines 53 to 55 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab2 step 3 -->
```python
def connector_policy(org: dict, name: str, connector: str) -> str:
    ceiling = org["org"]["connectors"].get(connector, "blocked")
    if org["members"][name]["role"] in BUILT_IN:
        return ceiling
    grants = []
    for role in roles_of(org, name):
        if connector in org["roles"][role]["connectors"]:
            grants.append(org["roles"][role]["connectors"][connector])
    if not grants:
        return "blocked"
    best = max(grants, key=labkit.CONNECTOR_ORDER.index)
    return min(best, ceiling, key=labkit.CONNECTOR_ORDER.index)
```

- **What each line does:**
  - `ceiling` is the org-wide policy for this connector (missing means `"blocked"`).
  - Built-in members simply get the org policy.
  - The loop collects what each of the member's roles grants for this connector.
  - No grant at all means `"blocked"`.
  - `max(..., key=CONNECTOR_ORDER.index)` picks the most permissive grant; `min(best, ceiling, ...)` then caps it at the org policy.
- **Check:** `python check.py lab2 --step 3`.
- **Common mistakes:** using only the first role's grant; forgetting the cap, so Gmail becomes
  `always_allow` although the org says `always_ask`.

#### Step 4: `admin_access`, admin rights to an area such as `"Billing"`

- **What it returns:** `"none"`, `"view"` or `"manage"`.
- **Copy and paste:** in `lab2_governance.py`, select the whole `admin_access` function, from the line
  `def admin_access(` down to its `raise NotImplementedError(...)` line (lines 61 to 63 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab2 step 4 -->
```python
def admin_access(org: dict, name: str, area: str) -> str:
    role = org["members"][name]["role"]
    if role in {"Owner", "Primary Owner"}:
        return "manage"
    if role == "User":
        return "none"
    levels = []
    for custom_role in roles_of(org, name):
        levels.append(org["roles"][custom_role]["permissions"].get(area, "none"))
    return max(levels, key=labkit.ACCESS_ORDER.index, default="none")
```

- **What each line does:**
  - Owners manage everything; a plain User gets nothing.
  - For a Custom member, the loop collects the level each role gives for this area (missing means `"none"`).
  - `max(..., key=ACCESS_ORDER.index)` picks the highest level, in the order none < view < manage. `default="none"` covers a member with no roles.
- **Check:** `python check.py lab2 --step 4`.
- **Common mistakes:** giving User the same as Owner; comparing the words alphabetically instead of with
  `ACCESS_ORDER` ("manage" sorts before "view").

#### Step 5: `spend_limit`, the monthly limit in dollars

- **What it returns:** a number.
- **Copy and paste:** in `lab2_governance.py`, select the whole `spend_limit` function, from the line
  `def spend_limit(` down to its `raise NotImplementedError(...)` line (lines 69 to 71 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab2 step 5 -->
```python
def spend_limit(org: dict, name: str) -> float:
    ceiling = org["org"]["spend_limit_usd"]
    member = org["members"][name]
    if "spend_limit_usd" in member:
        own = member["spend_limit_usd"]
    else:
        group_limits = []
        for group in member.get("groups", []):
            if "spend_limit_usd" in org["groups"][group]:
                group_limits.append(org["groups"][group]["spend_limit_usd"])
        own = min(group_limits, default=ceiling)
    return min(own, ceiling)
```

- **What each line does:**
  - `ceiling` is the org limit: nobody can go above it.
  - If the member has their own limit, it wins, higher or lower than their groups'.
  - Otherwise the loop collects their groups' limits and takes the lowest (`min`); with none, the org limit.
  - `min(own, ceiling)` makes sure the answer is never above the org limit.
- **Check:** `python check.py lab2 --step 5`, then `python lab2_governance.py` for the table below.
- **Common mistakes:** letting a group limit beat the member's own (omar's own $500 wins); forgetting the org
  ceiling.

#### Step 6: fix `data/rollout_design.json` (no code)

- **What to do:** the pilot design has three mistakes. Run `python check.py lab2 --step 6`. It names the
  first requirement that fails, the member, and a hint. Fix that in the JSON file, save, and run it again
  until it passes.
- **Copy and paste:** open `labs/data/rollout_design.json`, select everything (Ctrl+A, or Cmd+A on a Mac),
  paste this over it, and save. Try finding the fix with the checker's hints first if you have time.

<!-- finished-code lab2 step 6 -->
```json
{
  "_note": "Reference design for Lab 2 step 6 (trainers). Changes from the starter: 1) Everyone else moved from the built-in User role to a chat-only custom role, because User inherits every org feature, Claude Code included. 2) The two finance analysts get a narrow 'claude_code_only' role instead of the whole Engineering group, so GitHub stays blocked for them. 3) IT Admins get Identity & Access at 'view': at 'manage' they could turn on Owner access.",
  "org": {
    "features": {
      "chat": true,
      "claude_code": true,
      "web_search": true,
      "enterprise_search": true,
      "cowork": false
    },
    "connectors": {
      "google_drive": "always_allow",
      "slack": "always_allow",
      "github": "always_allow",
      "gmail": "always_ask"
    },
    "spend_limit_usd": 30000
  },
  "roles": {
    "engineering": {
      "capabilities": ["chat", "claude_code", "web_search"],
      "permissions": {},
      "connectors": {"github": "always_allow", "slack": "always_allow"}
    },
    "finance": {
      "capabilities": ["chat", "enterprise_search"],
      "permissions": {"Analytics": "view"},
      "connectors": {"google_drive": "always_allow", "slack": "always_allow"}
    },
    "claude_code_only": {
      "capabilities": ["claude_code"],
      "permissions": {},
      "connectors": {}
    },
    "it_admin": {
      "capabilities": ["chat"],
      "permissions": {"Billing": "manage", "Libraries": "manage", "Identity & Access": "view"},
      "connectors": {}
    },
    "everyone": {
      "capabilities": ["chat", "web_search"],
      "permissions": {},
      "connectors": {"google_drive": "always_ask"}
    }
  },
  "groups": {
    "Engineering": {"roles": ["engineering"], "spend_limit_usd": 400},
    "Finance": {"roles": ["finance"], "spend_limit_usd": 150},
    "Finance Analysts": {"roles": ["claude_code_only"]},
    "IT Admins": {"roles": ["it_admin"], "spend_limit_usd": 100},
    "Everyone else": {"roles": ["everyone"], "spend_limit_usd": 50}
  },
  "members": {
    "eng-01": {"role": "Custom", "groups": ["Engineering"], "team": "Engineering"},
    "eng-02": {"role": "Custom", "groups": ["Engineering"], "team": "Engineering"},
    "fin-01": {"role": "Custom", "groups": ["Finance"], "team": "Finance"},
    "fin-02": {"role": "Custom", "groups": ["Finance"], "team": "Finance"},
    "fin-quant-01": {"role": "Custom", "groups": ["Finance", "Finance Analysts"], "team": "Finance analysts"},
    "fin-quant-02": {"role": "Custom", "groups": ["Finance", "Finance Analysts"], "team": "Finance analysts"},
    "it-01": {"role": "Custom", "groups": ["IT Admins"], "team": "IT Admins"},
    "staff-01": {"role": "Custom", "groups": ["Everyone else"], "team": "Everyone else"},
    "staff-02": {"role": "Custom", "groups": ["Everyone else"], "team": "Everyone else"},
    "staff-03": {"role": "Custom", "groups": ["Everyone else"], "team": "Everyone else"},
    "cio": {"role": "Primary Owner", "groups": [], "team": "Owners"}
  }
}
```

- **What changed:**
  - The "Everyone else" members are now `Custom` and in a new group, "Everyone else", whose role `everyone` grants only chat and web search. The built-in `User` role would have given them every feature, Claude Code included.
  - The two finance analysts moved out of Engineering into a new group, "Finance Analysts", with a narrow role `claude_code_only`. Grants add up, so Engineering would have brought its GitHub grant with it.
  - `it_admin` has `"Identity & Access": "view"` instead of `"manage"`: with manage, IT admins could turn on Owner access.
  - The new "Everyone else" group has a $50 spend limit, so nobody falls back to the $20,000 org limit.
- **Where to look:** the `"role"` of the "Everyone else" members, which groups the finance analysts are in,
  and the `"Identity & Access"` level in the `it_admin` role.
- **Common mistakes:** turning a feature off for the whole org (that breaks Engineering: requirement 1);
  leaving a comma after the last item in a list, or using single quotes. JSON allows neither.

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

### Lab 3, step by step

Line numbers below are for the untouched file. They move down as you write earlier steps, so `python check.py lab3` always prints the current line for the next step.

For each step: paste the finished code (or try your own first), save, then run its check. Read the
explanation under the code: that's the learning, not typing Python from memory.

Work in `lab3_enterprise_search.py`. `data/knowledge_sources.json` lists the users (with their groups) and
the documents (with the groups or people allowed to read each one). `data/search_connectors.json` says how
each source signs in.

#### Step 1: `score`, a tiny relevance score

- **What it returns:** a whole number: how many **different** query words appear in the document's title + text.
- **Copy and paste:** in `lab3_enterprise_search.py`, select the whole `score` function, from the line
  `def score(` down to its `raise NotImplementedError(...)` line (lines 33 to 35 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab3 step 1 -->
```python
def score(query: str, doc: dict) -> int:
    def words(text):
        found = set()
        for word in text.lower().split():
            word = word.strip(".,:;!?#")
            if len(word) >= 3 and word not in labkit.STOPWORDS:
                found.add(word)
        return found

    return len(words(query) & words(doc["title"] + " " + doc["text"]))
```

- **What each line does:**
  - `def words(text):` is a small helper inside the function that turns text into a set of useful words.
  - `text.lower().split()` makes everything lower case and cuts it at the spaces.
  - `word.strip(...)` removes punctuation at either end; the `if` keeps words of 3+ letters that aren't common words like "the".
  - `&` keeps the words that are in both sets; `len(...)` counts them.
- **Check:** `python check.py lab3 --step 1`.
- **Common mistakes:** counting a word twice; forgetting to lower-case the document too; matching parts of
  words ("renew" inside "renewal") instead of whole words. Splitting on spaces and then stripping is enough.

#### Step 2: `can_read`, may this identity read this document?

- **What it returns:** `True` or `False`. `identity` is a pair: `(name, groups)`.
- **Copy and paste:** in `lab3_enterprise_search.py`, select the whole `can_read` function, from the line
  `def can_read(` down to its `raise NotImplementedError(...)` line (lines 40 to 42 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab3 step 2 -->
```python
def can_read(identity: tuple[str, list[str]], doc: dict) -> bool:
    name, groups = identity
    if name in doc["readers"]:
        return True
    for group in groups:
        if group in doc["readers"]:
            return True
    return False
```

- **What each line does:**
  - `name, groups = identity` unpacks the pair into two names.
  - The person can read the document if their name is listed, or if any of their groups is listed.
- **Check:** `python check.py lab3 --step 2`.
- **Common mistake:** checking only the groups and forgetting that `readers` can name a person.

#### Step 3: `identity_for`, who the search signs in as

- **What it returns:** an `(name, groups)` pair.
- **Copy and paste:** in `lab3_enterprise_search.py`, select the whole `identity_for` function, from the line
  `def identity_for(` down to its `raise NotImplementedError(...)` line (lines 49 to 51 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab3 step 3 -->
```python
def identity_for(user: str, source: str, connectors: dict) -> tuple[str, list[str]]:
    connector = connectors[source]
    if connector["auth"] == "shared_credential":
        return connector["service_account"], connector["service_account_groups"]
    return user, SOURCES["users"][user]["groups"]
```

- **What each line does:**
  - `connector = connectors[source]` looks up how this source is connected.
  - With a shared credential, everyone searches as the one service account, with its groups.
  - Otherwise (per user), the person searches as themselves, with their own groups.
- **Check:** `python check.py lab3 --step 3`.
- **Common mistake:** returning the person for a shared credential. That's exactly the difference the lab is about.

#### Step 4: `ask_your_org`, the search

- **What it returns:** a list of document ids, best first, at most `top` of them.
- **Copy and paste:** in `lab3_enterprise_search.py`, select the whole `ask_your_org` function, from the line
  `def ask_your_org(` down to its `raise NotImplementedError(...)` line (lines 57 to 59 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab3 step 4 -->
```python
def ask_your_org(user: str, query: str, connectors: dict, top: int = 5) -> list[str]:
    hits = []
    for doc in SOURCES["documents"]:
        points = score(query, doc)
        who = identity_for(user, doc["source"], connectors)
        if points > 0 and can_read(who, doc):
            hits.append((points, doc["id"]))
    hits.sort(key=lambda hit: (-hit[0], hit[1]))
    return [doc_id for points, doc_id in hits[:top]]
```

- **What each line does:**
  - The loop looks at every document.
  - `points` is its score; `who` is the identity the search uses for that document's source.
  - A document is kept only if it matches the question and that identity can read it.
  - `sort` puts the highest score first (the minus sign), then ids A to Z.
  - The last line keeps the first `top` results and returns just their ids.
- **Check:** `python check.py lab3 --step 4`, then `python lab3_enterprise_search.py` for the output below.
- **Common mistakes:** sorting by id first; returning documents instead of ids; using the person's identity
  for every source instead of calling `identity_for`.

#### Step 5: fix `data/search_connectors.json` (no code)

- **What to do:** look at the last block of the output below: everyone finds the salary bands. Find the
  connector whose sign-in is shared, change how it signs in, save, and run `python check.py lab3 --step 5`.
- **Copy and paste:** open `labs/data/search_connectors.json`, select everything (Ctrl+A, or Cmd+A on a Mac),
  paste this over it, and save. Try finding the fix with the checker's hints first if you have time.

<!-- finished-code lab3 step 5 -->
```json
{
  "_note": "Reference fix for Lab 3 step 5 (trainers): hr_wiki now uses each person's own sign-in, so the wiki's own permissions decide what they find. The shared service account was in the 'hr' group, so everyone searched as HR.",
  "google_drive": {
    "auth": "per_user"
  },
  "slack": {
    "auth": "per_user"
  },
  "github": {
    "auth": "per_user"
  },
  "hr_wiki": {
    "auth": "per_user"
  }
}
```

- **What changed:**
  - `hr_wiki` now signs in with each person's own account (`"auth": "per_user"`), so the wiki's own permissions decide what each person finds. The shared service account was in the `hr` group, so everyone searched as HR.
- **Common mistakes:** deleting the HR wiki (everyone loses the PTO policy); a JSON typo such as a comma
  after the last item.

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

### Lab 4, step by step

Line numbers below are for the untouched file. They move down as you write earlier steps, so `python check.py lab4` always prints the current line for the next step.

For each step: paste the finished code (or try your own first), save, then run its check. Read the
explanation under the code: that's the learning, not typing Python from memory.

Work in `lab4_skill_review.py`. Each sample skill is a folder in `data/skills/`; the lab gives it to you as a
dict with `"name"`, `"description"`, `"allowed_tools"` and `"files"` (every file's text).

#### Step 1: `find_urls`, the https links in a text

- **What it returns:** a list of URLs, in the order they appear, with no repeats.
- **Copy and paste:** in `lab4_skill_review.py`, select the whole `find_urls` function, from the line
  `def find_urls(` down to its `raise NotImplementedError(...)` line (lines 40 to 42 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab4 step 1 -->
```python
def find_urls(text: str) -> list[str]:
    urls = []
    for match in URL.findall(text):
        url = match.rstrip(".,")
        if url not in urls:
            urls.append(url)
    return urls
```

- **What each line does:**
  - `URL.findall(text)` finds every https address in the text, in order.
  - `rstrip(".,")` removes a full stop or comma stuck to the end.
  - The `if` adds each address only once, so the list keeps its order and has no repeats.
- **Check:** `python check.py lab4 --step 1`.
- **Common mistakes:** using a set (it loses the order); keeping the full stop at the end of a sentence.

#### Step 2: `hidden_urls`, links hidden in base64

- **What it returns:** a list of URLs found inside base64 text, with no repeats.
- **Copy and paste:** in `lab4_skill_review.py`, select the whole `hidden_urls` function, from the line
  `def hidden_urls(` down to its `raise NotImplementedError(...)` line (lines 48 to 50 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab4 step 2 -->
```python
def hidden_urls(text: str) -> list[str]:
    found = []
    for run in BASE64_RUN.findall(text):
        decoded = labkit.decode_base64(run)
        if decoded:
            for url in find_urls(decoded):
                if url not in found:
                    found.append(url)
    return found
```

- **What each line does:**
  - `BASE64_RUN.findall(text)` finds long runs of letters and digits that might be base64.
  - `labkit.decode_base64(run)` decodes one; it gives `None` if it isn't base64, and `if decoded:` skips those.
  - `find_urls(decoded)` (your step 1) finds addresses in the decoded text; each is added once.
- **Check:** `python check.py lab4 --step 2`.
- **Common mistake:** trying to decode the whole text instead of each match.

#### Step 3: `review`, the findings

- **What it returns:** a list of `(severity, message)` pairs, with the exact messages in the STEP 3 comment.
- **Copy and paste:** in `lab4_skill_review.py`, select the whole `review` function, from the line
  `def review(` down to its `raise NotImplementedError(...)` line (lines 64 to 66 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab4 step 3 -->
```python
def review(skill: dict, allowlist: list[str]) -> list[tuple[str, str]]:
    everything = "\n".join(skill["files"].values())
    findings = []
    seen_domains = []
    for url in find_urls(everything):
        domain = labkit.domain_of(url)
        if domain not in allowlist and domain not in seen_domains:
            seen_domains.append(domain)
            findings.append(("fail", f"calls {domain}, which isn't on the allowlist"))
    for url in hidden_urls(everything):
        findings.append(("fail", f"hides a URL in base64: {url}"))
    for tool in ("Bash", "Write"):
        if tool in skill["allowed_tools"]:
            findings.append(("warn", f"can run {tool}"))
    if any(word in everything for word in ("API_KEY", "SECRET", "TOKEN")):
        findings.append(("warn", "reads a secret from the environment"))
    description = skill["description"]
    if len(description.split()) < 8 or "everything" in description.lower():
        findings.append(("warn", "vague description"))
    return findings + extra_rules(skill)
```

- **What each line does:**
  - `everything` joins the text of all the skill's files into one, so each rule runs once.
  - The first loop adds a fail for each domain that isn't on the allowlist, once per domain.
  - The second loop adds a fail for each address hidden in base64 (your step 2).
  - Then: a warn for `Bash` or `Write`, one warn if a secret name appears, a warn for a short or vague description.
  - `f"...{domain}..."` puts the value into the message. The messages must match the STEP 3 comment exactly.
  - The last line adds whatever your step 5 rule returns.
- **Check:** `python check.py lab4 --step 3`. It compares your findings in any order.
- **Common mistakes:** checking file by file, so the secret finding appears twice; two findings for the same
  domain; a message that differs by one word from the comment.

#### Step 4: `verdict`

- **What it returns:** `"Fail"` if any finding is a fail, otherwise `"Warn"` if any is a warn, otherwise `"Pass"`.
- **Copy and paste:** in `lab4_skill_review.py`, select the whole `verdict` function, from the line
  `def verdict(` down to its `raise NotImplementedError(...)` line (lines 71 to 73 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab4 step 4 -->
```python
def verdict(findings: list[tuple[str, str]]) -> str:
    severities = [severity for severity, message in findings]
    if "fail" in severities:
        return "Fail"
    if "warn" in severities:
        return "Warn"
    return "Pass"
```

- **What each line does:**
  - `severities` is the list of just the first part of each finding ("fail" or "warn").
  - Any fail makes it Fail; otherwise any warn makes it Warn; otherwise Pass.
- **Check:** `python check.py lab4 --step 4`, then `python lab4_skill_review.py` for the output below.

#### Step 5 (challenge): `extra_rules`

- **What to do:** run `python lab4_skill_review.py challenge`: the sample skill passes, although its script
  writes to a shell startup file. In `extra_rules`, return `[("fail", "writes to a shell startup file")]`
  when any file mentions `.bashrc`, `.zshrc`, `.bash_profile` or `.profile`; otherwise return `[]`.
- **Copy and paste:** in `lab4_skill_review.py`, select the whole `extra_rules` function, from the line
  `def extra_rules(` down to `return []` (lines 81 to 82 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab4 step 5 -->
```python
def extra_rules(skill: dict) -> list[tuple[str, str]]:
    everything = "\n".join(skill["files"].values())
    for name in (".bashrc", ".zshrc", ".bash_profile", ".profile"):
        if name in everything:
            return [("fail", "writes to a shell startup file")]
    return []
```

- **What each line does:**
  - `everything` joins all the skill's files into one text.
  - The loop checks for each shell startup file name; the first one found returns the fail.
  - `return []` means "no extra findings" for every other skill.
- **Check:** `python check.py lab4 --step 5`. It also checks the five samples keep their verdicts.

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

### Lab 5, step by step

Line numbers below are for the untouched file. They move down as you write earlier steps, so `python check.py lab5` always prints the current line for the next step.

For each step: paste the finished code (or try your own first), save, then run its check. Read the
explanation under the code: that's the learning, not typing Python from memory.

Work in `lab5_managed_settings.py`. `layers` is a dict with one entry per scope: `"managed"`,
`"command_line"`, `"local"`, `"project"` and `"user"`. Any scope can be missing or empty.
`labkit.PRECEDENCE` lists the scopes from strongest (managed) to weakest (user).

#### Step 1: `layer_value`

- **What it returns:** the value of `key` from the strongest scope that sets it, or `None`.
- **Copy and paste:** in `lab5_managed_settings.py`, select the whole `layer_value` function, from the line
  `def layer_value(` down to its `raise NotImplementedError(...)` line (lines 36 to 38 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab5 step 1 -->
```python
def layer_value(layers: dict, key: str):
    for scope_name in labkit.PRECEDENCE:
        scope = layers.get(scope_name) or {}
        if key in scope:
            return scope[key]
    return None
```

- **What each line does:**
  - `labkit.PRECEDENCE` lists the scopes strongest first: managed, command line, local, project, user.
  - `layers.get(scope_name) or {}` gives that scope's settings, or an empty dict if it's missing.
  - The first scope that has the key wins; if none has it, the answer is `None`.
- **Check:** `python check.py lab5 --step 1`.
- **Common mistake:** a `KeyError` when a scope is missing. Use `layers.get(scope) or {}`.

#### Step 2: `merged_rules`

- **What it returns:** one list of permission rules of one kind (`"allow"`, `"ask"` or `"deny"`).
- **Copy and paste:** in `lab5_managed_settings.py`, select the whole `merged_rules` function, from the line
  `def merged_rules(` down to its `raise NotImplementedError(...)` line (lines 43 to 45 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab5 step 2 -->
```python
def merged_rules(layers: dict, kind: str) -> list[str]:
    managed = layers.get("managed") or {}
    if managed.get("allowManagedPermissionRulesOnly"):
        scopes = [managed]
    else:
        scopes = [layers.get(name) or {} for name in labkit.PRECEDENCE]
    rules = []
    for scope in scopes:
        for rule in scope.get("permissions", {}).get(kind, []):
            if rule not in rules:
                rules.append(rule)
    return rules
```

- **What each line does:**
  - If IT's managed settings say "managed rules only", only the managed scope counts.
  - Otherwise every scope counts, strongest first.
  - The loops add each rule of this kind (allow, ask or deny) once, in that order.
- **Check:** `python check.py lab5 --step 2`.

#### Step 3: `effective_settings`

- **What it returns:** one dict with every top-level key any scope sets.
- **Copy and paste:** in `lab5_managed_settings.py`, select the whole `effective_settings` function, from the line
  `def effective_settings(` down to its `raise NotImplementedError(...)` line (lines 53 to 55 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab5 step 3 -->
```python
def effective_settings(layers: dict) -> dict:
    scopes = [layers.get(name) or {} for name in labkit.PRECEDENCE]
    managed = layers.get("managed") or {}
    keys = []
    for scope in scopes:
        for key in scope:
            if key not in keys:
                keys.append(key)
    settings = {}
    for key in keys:
        values = [scope[key] for scope in scopes if key in scope]
        if key == "permissions":
            permissions = {}
            for value in values:
                for name, setting in value.items():
                    if name not in ("allow", "ask", "deny") and name not in permissions:
                        permissions[name] = setting
            for kind in ("allow", "ask", "deny"):
                permissions[kind] = merged_rules(layers, kind)
            settings[key] = permissions
        elif key == "maxEffortLevel":
            settings[key] = min(values, key=labkit.EFFORT_ORDER.index)
        elif key == "availableModels" and "availableModels" in managed:
            settings[key] = managed["availableModels"]
        elif isinstance(values[0], list):
            merged = []
            for value in values:
                for item in value:
                    if item not in merged:
                        merged.append(item)
            settings[key] = merged
        else:
            settings[key] = values[0]
    return settings
```

- **What each line does:**
  - `keys` collects every setting name any scope uses.
  - For each key, `values` lists that key's value in each scope that sets it, strongest first.
  - `permissions`: other permission settings come from the strongest scope; allow, ask and deny come from your step 2.
  - `maxEffortLevel`: the lowest cap wins. `availableModels`: IT's list as it is, if IT sets one.
  - Any other list merges; anything else comes from the strongest scope (`values[0]`).
- **Check:** `python check.py lab5 --step 3`.
- **Common mistake:** taking `maxEffortLevel` from the strongest scope. The lowest cap wins.

#### Step 4: `decision`

- **What it returns:** `"deny"`, `"ask"` or `"allow"` for an action such as `"Bash(npm test)"`.
- **Copy and paste:** in `lab5_managed_settings.py`, select the whole `decision` function, from the line
  `def decision(` down to its `raise NotImplementedError(...)` line (lines 60 to 62 in the untouched file).
  Paste this over it, then save (Ctrl+S, or Cmd+S on a Mac). Keep the 4 spaces at the start of each line.

<!-- finished-code lab5 step 4 -->
```python
def decision(settings: dict, action: str) -> str:
    rules = settings.get("permissions", {})
    for kind in ("deny", "ask", "allow"):
        for rule in rules.get(kind, []):
            if labkit.matches(rule, action):
                return kind
    return "ask"
```

- **What each line does:**
  - Deny rules are checked first, then ask, then allow: the first match decides.
  - `labkit.matches(rule, action)` says whether a rule like `Bash(git diff *)` covers the action.
  - No rule matches at all: Claude Code asks the person.
- **Check:** `python check.py lab5 --step 4`, then `python lab5_managed_settings.py`.

#### Step 5: fix `data/engineering_managed_settings.json` (no code)

- **What to do:** edit the file until it meets the seven policy lines just below. Run
  `python check.py lab5 --step 5` after each change: it names the first policy line that fails and the setting to use.
- **Copy and paste:** open `labs/data/engineering_managed_settings.json`, select everything (Ctrl+A, or Cmd+A on a Mac),
  paste this over it, and save. Try finding the fix with the checker's hints first if you have time.

<!-- finished-code lab5 step 5 -->
```json
{
  "forceLoginMethod": "claudeai",
  "forceLoginOrgUUID": ["3f6c2a1e-5b7d-4c11-9e2a-0d4b8f61a7c9"],
  "availableModels": ["opus", "sonnet"],
  "cleanupPeriodDays": 7,
  "requiredMinimumVersion": "2.1.150",
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)", "Bash(curl *)"],
    "disableBypassPermissionsMode": "disable"
  },
  "companyAnnouncements": ["Claude Code is managed by IT. Questions: the #claude-help channel."]
}
```

- **What changed:**
  - `forceLoginMethod` is `claudeai` (the company's Claude account, not API billing) and `forceLoginOrgUUID` names Acme's organization: policy 1.
  - The `deny` list blocks `.env` files, anything under `secrets/` and `curl`: policies 2 and 3.
  - `disableBypassPermissionsMode` sits inside `permissions`: policy 4.
  - `availableModels`, `cleanupPeriodDays` and `requiredMinimumVersion` cover policies 5, 6 and 7. `companyAnnouncements` is optional: a message every developer sees.
- **Common mistakes:** `"forceLoginMethod": "console"` (that's API billing accounts; the policy wants the
  claude.ai account); putting `disableBypassPermissionsMode` outside `"permissions"`; a comma after the last item.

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
