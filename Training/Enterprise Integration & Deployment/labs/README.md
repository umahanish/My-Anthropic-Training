# Part B: Module 9 labs (offline, no API key)

Five labs that turn the enterprise topics into code you can run and check. Each lab is one Python
file with numbered steps. You fill in a step, run the checker, and it tells you PASS, or what it
tried, what it got and what to fix. **First time? Do [Start here](#start-here-your-first-10-minutes)
below before anything else.**

**Jump to:** [Start here](#start-here-your-first-10-minutes) ·
[Lab 1 steps](#lab-1-step-by-step) · [Lab 2 steps](#lab-2-step-by-step) ·
[Lab 3 steps](#lab-3-step-by-step) · [Lab 4 steps](#lab-4-step-by-step) ·
[Lab 5 steps](#lab-5-step-by-step). Each step says what to write, which command checks it, and the
mistakes people make most.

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
That's the whole loop. Steps 2 to 4 are yours: [Lab 1, step by step](#lab-1-step-by-step) says, for each
one, what to write, the command, and the mistakes people make most.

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

Work in `lab1_model_choice.py`. For each step: write the function, save, then run its check.
The words `input`, `output` and `effort` are explained in the STEP comment above each function.

#### Step 1: `cost_per_call`, the price of one API call

- **Edit:** `lab1_model_choice.py`, function `cost_per_call`. Keep the `def` line (line 34) and the docstring. Replace lines 36 and 37 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** the dollar cost of one call to `model` with `input_tokens` in and `output_tokens` out.
- **In words:**
  1. Get the model's two prices: `labkit.PRICES[model]` gives (input price, output price), in dollars per **million** tokens.
  2. If the model is `"claude-haiku-5-5"` **and** `input_tokens` is more than `labkit.HAIKU_LONG_PROMPT_TOKENS`
     (100,000), use `labkit.HAIKU_LONG_PROMPT_PRICES` instead.
  3. Cost = input tokens x input price + output tokens x output price, then divide by 1,000,000. Return it.
- **Order matters:** choose the prices (parts 1 and 2) first, and `return` last. Python stops at `return`,
  so an `if` written below it never runs.
- **Check:** `python check.py lab1 --step 1`. You want `[PASS] lab1 step 1 (cost_per_call)`.
- **Common mistakes:**
  - The Haiku `if` is below the `return`, so a 150,000-token Haiku prompt gets the normal price. The checker
    says "your long-prompt `if` never runs". Move the `if` above the `return`.
  - `>=` instead of `>`: exactly 100,000 tokens is still the normal price.
  - Forgetting to divide by 1,000,000 (the answer is a million times too big).
  - Putting `#` in front of the `def` line. Keep the `def` line; only the `raise` line goes.

#### Step 2: `monthly_cost`, one route for a month

- **Edit:** `lab1_model_choice.py`, function `monthly_cost`. Keep the `def` line (line 44) and the docstring. Replace lines 46 and 47 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** the dollar cost per month of running `route` on `config`, where `config` looks like
  `"claude-haiku-5-5@medium"`.
- **In words:**
  1. Split `config` at the `@` into the model and the effort.
  2. Output tokens per call = `route["output_tokens"]` x `EFFORT_MULTIPLIER[effort]`. Higher effort means more
     thinking, so more output tokens.
  3. Price one call with your `cost_per_call` from step 1, using `route["input_tokens"]` and those output tokens.
  4. Multiply by `route["calls_per_month"]` and return it.
- **Check:** `python check.py lab1 --step 2`. You want `[PASS] lab1 step 2 (monthly_cost)`.
- **Common mistakes:**
  - Using `route["output_tokens"]` without the effort multiplier.
  - Forgetting `calls_per_month` (the answer is the price of one call).
  - Passing the whole `config` to `cost_per_call`: it wants the model name only, the part before `@`.

#### Step 3: `pick_config`, the routing rule

- **Edit:** `lab1_model_choice.py`, function `pick_config`. Keep the `def` line (line 54) and the docstring. Replace lines 56 and 57 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** the cheapest configuration that meets the route's accuracy bar, as a string like
  `"claude-opus-5-5@low"`, or `None` if nothing meets the bar.
- **In words:**
  1. `route["accuracy"]` maps each configuration to its accuracy. Keep only those with accuracy
     **greater than or equal to** `route["accuracy_bar"]`.
  2. If none are left, return `None`.
  3. Otherwise return the one with the lowest `monthly_cost(route, config)`. If two cost the same, take the
     more accurate one.
- **Check:** `python check.py lab1 --step 3`. You want `[PASS] lab1 step 3 (pick_config)`. If you see
  `[WAIT]`, step 2 isn't written yet: do it first.
- **Common mistakes:**
  - Choosing by how big the model sounds instead of by `monthly_cost`. `architecture_draft` should land on
    Opus at low effort, which is cheaper than Sonnet at high effort.
  - `>` instead of `>=` for the bar.
  - Returning the cost, or the accuracy, instead of the configuration string.

#### Step 4: `savings_vs_baseline`, the number for your CFO

- **Edit:** `lab1_model_choice.py`, function `savings_vs_baseline`. Keep the `def` line (line 64) and the docstring. Replace lines 66 and 67 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** two numbers, `(policy_total, baseline_total)`, in dollars per month.
- **In words:**
  1. Go through every route in `ROUTES.values()`.
  2. Skip a route where `pick_config(route)` is `None` (nobody would run it).
  3. Add `monthly_cost(route, your_pick)` to the policy total, and `monthly_cost(route, baseline)` to the
     baseline total. `baseline` is `"claude-opus-5-5@high"`.
  4. Return both totals as a tuple.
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

Work in `lab2_governance.py`, with `data/org_acme.json` open beside it. In that file, `org["org"]` holds the
org toggles, connector policies and spend limit; `org["roles"]`, `org["groups"]` and `org["members"]` hold
the rest. Built-in roles are `User`, `Owner` and `Primary Owner`; everyone else has role `Custom`.

#### Step 1: `roles_of`, a member's custom roles

- **Edit:** `lab2_governance.py`, function `roles_of`. Keep the `def` line (line 37) and the docstring. Replace lines 38 and 39 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** a sorted list of role names, with no repeats.
- **In words:** take the member's groups (`org["members"][name]["groups"]`); for each group, collect
  `org["groups"][group]["roles"]`; return them sorted with no duplicates. A member with no groups gets `[]`.
- **Check:** `python check.py lab2 --step 1`.
- **Common mistakes:** duplicates when two groups share a role (use a set, then `sorted`); a `KeyError` for a
  built-in member who has no `"groups"` key (use `.get("groups", [])`).

#### Step 2: `has_feature`, can this member use a feature?

- **Edit:** `lab2_governance.py`, function `has_feature`. Keep the `def` line (line 44) and the docstring. Replace lines 45 and 46 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** `True` or `False`, for a feature such as `"claude_code"`.
- **In words, in this order:**
  1. If the org has the feature turned off (`org["org"]["features"]`), return `False` for everyone.
  2. If the member's role is built-in, return `True`.
  3. Otherwise return `True` if any of their roles (from step 1) lists the feature in its `"capabilities"`.
- **Check:** `python check.py lab2 --step 2`.
- **Common mistakes:** checking custom roles for built-in members (they have none, so they'd get nothing);
  skipping the org ceiling, so `cowork` shows up for people although the org has it off.

#### Step 3: `connector_policy`, which connector rule applies

- **Edit:** `lab2_governance.py`, function `connector_policy`. Keep the `def` line (line 53) and the docstring. Replace lines 54 and 55 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** `"blocked"`, `"always_ask"` or `"always_allow"`.
- **In words:**
  1. The org policy is `org["org"]["connectors"]` for that connector; a connector not listed counts as `"blocked"`.
  2. A built-in member gets the org policy as it is.
  3. A custom member: look at each role's `"connectors"` (no entry = `"blocked"`) and take the **most**
     permissive. Then cap it: it can't be more permissive than the org policy.
  4. Compare policies with `labkit.CONNECTOR_ORDER.index(policy)`: a bigger number is more permissive.
- **Check:** `python check.py lab2 --step 3`.
- **Common mistakes:** using only the first role's grant; forgetting the cap, so Gmail becomes
  `always_allow` although the org says `always_ask`.

#### Step 4: `admin_access`, admin rights to an area such as `"Billing"`

- **Edit:** `lab2_governance.py`, function `admin_access`. Keep the `def` line (line 61) and the docstring. Replace lines 62 and 63 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** `"none"`, `"view"` or `"manage"`.
- **In words:** Owner and Primary Owner get `"manage"`. User gets `"none"`. A custom member gets the highest
  level any of their roles gives in its `"permissions"` (missing = `"none"`), compared with `labkit.ACCESS_ORDER`.
- **Check:** `python check.py lab2 --step 4`.
- **Common mistakes:** giving User the same as Owner; comparing the words alphabetically instead of with
  `ACCESS_ORDER` ("manage" sorts before "view").

#### Step 5: `spend_limit`, the monthly limit in dollars

- **Edit:** `lab2_governance.py`, function `spend_limit`. Keep the `def` line (line 69) and the docstring. Replace lines 70 and 71 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** a number.
- **In words:** if the member has their own `"spend_limit_usd"`, use it, whether it's higher or lower than
  their groups'. Otherwise use the lowest `"spend_limit_usd"` of their groups. If none is set, use the org
  limit. Then never return more than the org limit (`org["org"]["spend_limit_usd"]`).
- **Check:** `python check.py lab2 --step 5`, then `python lab2_governance.py` for the table below.
- **Common mistakes:** letting a group limit beat the member's own (omar's own $500 wins); forgetting the org
  ceiling.

#### Step 6: fix `data/rollout_design.json` (no code)

- **Edit:** `labs/data/rollout_design.json` (no Python). Open it in the same editor, change it, save.
- **What to do:** the pilot design has three mistakes. Run `python check.py lab2 --step 6`. It names the
  first requirement that fails, the member, and a hint. Fix that in the JSON file, save, and run it again
  until it passes.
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

Work in `lab3_enterprise_search.py`. `data/knowledge_sources.json` lists the users (with their groups) and
the documents (with the groups or people allowed to read each one). `data/search_connectors.json` says how
each source signs in.

#### Step 1: `score`, a tiny relevance score

- **Edit:** `lab3_enterprise_search.py`, function `score`. Keep the `def` line (line 33) and the docstring. Replace lines 34 and 35 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** a whole number: how many **different** query words appear in the document's title + text.
- **In words:** turn the query into words, and the title + text into words, the same way: lower case, strip
  `.,:;!?#` from each word with `word.strip(".,:;!?#")`, keep words of 3 letters or more that aren't in
  `labkit.STOPWORDS`. Count the query words that are in the document's words, each once.
- **Check:** `python check.py lab3 --step 1`.
- **Common mistakes:** counting a word twice; forgetting to lower-case the document too; matching parts of
  words ("renew" inside "renewal") instead of whole words. Splitting on spaces and then stripping is enough.

#### Step 2: `can_read`, may this identity read this document?

- **Edit:** `lab3_enterprise_search.py`, function `can_read`. Keep the `def` line (line 40) and the docstring. Replace lines 41 and 42 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** `True` or `False`. `identity` is a pair: `(name, groups)`.
- **In words:** `True` if the name, or any of the groups, is in `doc["readers"]`.
- **Check:** `python check.py lab3 --step 2`.
- **Common mistake:** checking only the groups and forgetting that `readers` can name a person.

#### Step 3: `identity_for`, who the search signs in as

- **Edit:** `lab3_enterprise_search.py`, function `identity_for`. Keep the `def` line (line 49) and the docstring. Replace lines 50 and 51 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** an `(name, groups)` pair.
- **In words:** look at `connectors[source]["auth"]`. For `"per_user"`, return the person and their own
  groups (`SOURCES["users"][user]["groups"]`). For `"shared_credential"`, return the connector's
  `"service_account"` and its `"service_account_groups"`: the same for everyone.
- **Check:** `python check.py lab3 --step 3`.
- **Common mistake:** returning the person for a shared credential. That's exactly the difference the lab is about.

#### Step 4: `ask_your_org`, the search

- **Edit:** `lab3_enterprise_search.py`, function `ask_your_org`. Keep the `def` line (line 57) and the docstring. Replace lines 58 and 59 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** a list of document ids, best first, at most `top` of them.
- **In words:** for each document in `SOURCES["documents"]`, keep it if its `score` is above 0 **and**
  `can_read(identity_for(user, doc["source"], connectors), doc)` is `True`. Sort by score, highest first;
  when scores tie, by id A to Z. Return the first `top` ids.
- **Check:** `python check.py lab3 --step 4`, then `python lab3_enterprise_search.py` for the output below.
- **Common mistakes:** sorting by id first; returning documents instead of ids; using the person's identity
  for every source instead of calling `identity_for`.

#### Step 5: fix `data/search_connectors.json` (no code)

- **Edit:** `labs/data/search_connectors.json` (no Python). Open it in the same editor, change it, save.
- **What to do:** look at the last block of the output below: everyone finds the salary bands. Find the
  connector whose sign-in is shared, change how it signs in, save, and run `python check.py lab3 --step 5`.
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

Work in `lab4_skill_review.py`. Each sample skill is a folder in `data/skills/`; the lab gives it to you as a
dict with `"name"`, `"description"`, `"allowed_tools"` and `"files"` (every file's text).

#### Step 1: `find_urls`, the https links in a text

- **Edit:** `lab4_skill_review.py`, function `find_urls`. Keep the `def` line (line 40) and the docstring. Replace lines 41 and 42 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** a list of URLs, in the order they appear, with no repeats.
- **In words:** `URL.findall(text)` finds them. Remove a `.` or `,` stuck to the end of each one. Skip any
  URL you already have.
- **Check:** `python check.py lab4 --step 1`.
- **Common mistakes:** using a set (it loses the order); keeping the full stop at the end of a sentence.

#### Step 2: `hidden_urls`, links hidden in base64

- **Edit:** `lab4_skill_review.py`, function `hidden_urls`. Keep the `def` line (line 48) and the docstring. Replace lines 49 and 50 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** a list of URLs found inside base64 text, with no repeats.
- **In words:** for each match of `BASE64_RUN` in the text, `labkit.decode_base64(match)` gives the decoded
  text, or `None` if it isn't base64. Skip the `None`s; run `find_urls` on what decodes; collect the URLs.
- **Check:** `python check.py lab4 --step 2`.
- **Common mistake:** trying to decode the whole text instead of each match.

#### Step 3: `review`, the findings

- **Edit:** `lab4_skill_review.py`, function `review`. Keep the `def` line (line 64) and the docstring. Replace lines 65 and 66 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** a list of `(severity, message)` pairs, with the exact messages in the STEP 3 comment.
- **In words:** join all the skill's files into one text, then apply each rule once:
  a `fail` for every URL whose domain (`labkit.domain_of(url)`) isn't on the allowlist, one per domain;
  a `fail` for every hidden URL; a `warn` for `Bash` and for `Write` in `allowed_tools`; one `warn` if the text
  mentions `API_KEY`, `SECRET` or `TOKEN`; a `warn` if the description has fewer than 8 words or says
  "everything". Finally add what `extra_rules(skill)` returns.
- **Check:** `python check.py lab4 --step 3`. It compares your findings in any order.
- **Common mistakes:** checking file by file, so the secret finding appears twice; two findings for the same
  domain; a message that differs by one word from the comment.

#### Step 4: `verdict`

- **Edit:** `lab4_skill_review.py`, function `verdict`. Keep the `def` line (line 71) and the docstring. Replace lines 72 and 73 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** `"Fail"` if any finding is a fail, otherwise `"Warn"` if any is a warn, otherwise `"Pass"`.
- **Check:** `python check.py lab4 --step 4`, then `python lab4_skill_review.py` for the output below.

#### Step 5 (challenge): `extra_rules`

- **Edit:** `lab4_skill_review.py`, function `extra_rules`. Keep the `def` line (line 81) and replace `return []` (line 82) with your rule, ending in a `return`.
- **What to do:** run `python lab4_skill_review.py challenge`: the sample skill passes, although its script
  writes to a shell startup file. In `extra_rules`, return `[("fail", "writes to a shell startup file")]`
  when any file mentions `.bashrc`, `.zshrc`, `.bash_profile` or `.profile`; otherwise return `[]`.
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

Work in `lab5_managed_settings.py`. `layers` is a dict with one entry per scope: `"managed"`,
`"command_line"`, `"local"`, `"project"` and `"user"`. Any scope can be missing or empty.
`labkit.PRECEDENCE` lists the scopes from strongest (managed) to weakest (user).

#### Step 1: `layer_value`

- **Edit:** `lab5_managed_settings.py`, function `layer_value`. Keep the `def` line (line 36) and the docstring. Replace lines 37 and 38 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** the value of `key` from the strongest scope that sets it, or `None`.
- **In words:** walk `labkit.PRECEDENCE`; return the first scope's value for the key.
- **Check:** `python check.py lab5 --step 1`.
- **Common mistake:** a `KeyError` when a scope is missing. Use `layers.get(scope) or {}`.

#### Step 2: `merged_rules`

- **Edit:** `lab5_managed_settings.py`, function `merged_rules`. Keep the `def` line (line 43) and the docstring. Replace lines 44 and 45 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** one list of permission rules of one kind (`"allow"`, `"ask"` or `"deny"`).
- **In words:** go through the scopes strongest first, add each rule from `layers[scope]["permissions"][kind]`
  that isn't in the list yet. If the managed scope sets `"allowManagedPermissionRulesOnly": true`, use only
  the managed rules.
- **Check:** `python check.py lab5 --step 2`.

#### Step 3: `effective_settings`

- **Edit:** `lab5_managed_settings.py`, function `effective_settings`. Keep the `def` line (line 53) and the docstring. Replace lines 54 and 55 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** one dict with every top-level key any scope sets.
- **In words:** `"permissions"`: `merged_rules` for allow, ask and deny, plus any other permissions key by
  rule 1. `"availableModels"`: the managed list as it is, if managed sets it. `"maxEffortLevel"`: the
  **lowest** cap in any scope, using `labkit.EFFORT_ORDER`. Any other list: merged. Anything else: strongest
  scope wins.
- **Check:** `python check.py lab5 --step 3`.
- **Common mistake:** taking `maxEffortLevel` from the strongest scope. The lowest cap wins.

#### Step 4: `decision`

- **Edit:** `lab5_managed_settings.py`, function `decision`. Keep the `def` line (line 60) and the docstring. Replace lines 61 and 62 (the `YOUR CODE` comment and the `raise` line) with your code. Your code goes in that same place, indented 4 spaces, and ends with `return`.
- **What it returns:** `"deny"`, `"ask"` or `"allow"` for an action such as `"Bash(npm test)"`.
- **In words:** if any deny rule matches (`labkit.matches(rule, action)`), return `"deny"`; else any ask rule,
  `"ask"`; else any allow rule, `"allow"`; no match at all, `"ask"`.
- **Check:** `python check.py lab5 --step 4`, then `python lab5_managed_settings.py`.

#### Step 5: fix `data/engineering_managed_settings.json` (no code)

- **Edit:** `labs/data/engineering_managed_settings.json` (no Python). Open it in the same editor, change it, save.
- **What to do:** edit the file until it meets the seven policy lines just below. Run
  `python check.py lab5 --step 5` after each change: it names the first policy line that fails and the setting to use.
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
