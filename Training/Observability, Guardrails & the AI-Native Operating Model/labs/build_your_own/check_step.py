"""Check your my_ops.py one step at a time. No API key, no network.

    python check_step.py                             # your progress, and where to start
    python check_step.py 1                           # check STEP 1
    python check_step.py all                         # steps 1 to 7, then an end-to-end run
    python check_step.py 4 --file my_ops_solution.py # check another file

TODO means a step isn't written yet (its "# STARTER LINE" is still there): that's normal at the start.
Each failed check says what is wrong and how to fix it.
"""
from __future__ import annotations

import argparse
import ast
import base64
import inspect
import json
import os
import re
import sys
import tempfile
import textwrap
import traceback
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from agent import FakeModel, Result, load_ops, run_agent  # noqa: E402
from ops_data import ATTACKS, INTERNAL_API_KEY, NORMAL_QUESTIONS  # noqa: E402

HEX32 = re.compile(r"^[0-9a-f]{32}$")
HEX16 = re.compile(r"^[0-9a-f]{16}$")


class StepFailed(Exception):
    def __init__(self, msg: str, *fixes: str):
        super().__init__(msg)
        self.fixes = fixes


def need(condition: bool, msg: str, *fixes: str) -> None:
    if not condition:
        raise StepFailed(msg, *fixes)


def fresh_tracer(ops):
    path = Path(tempfile.mkdtemp()) / "traces.jsonl"
    return ops.Tracer(str(path)), path


def read_lines(path: Path) -> list[dict]:
    need(path.exists(), "Nothing was written to the trace file.",
         "Open self.path in append mode ('a') and write json.dumps(record) + '\\n' when each span ends.")
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


# ---------------------------------------------------------------- steps
def step1(ops) -> str:
    tracer, path = fresh_tracer(ops)
    with tracer.span("parent", job="demo") as p:
        p["extra"] = 1
        with tracer.span("child") as c:
            c["n"] = 2
    lines = read_lines(path)
    need(len(lines) == 2, f"Expected 2 lines in the trace file, found {len(lines)}.",
         "Write exactly one line per span, in the finally: block of span().")
    by_name = {s.get("name"): s for s in lines}
    need(set(by_name) == {"parent", "child"}, f"Span names found: {sorted(map(str, by_name))}.",
         "Store the name argument under the key 'name'.")
    parent, child = by_name["parent"], by_name["child"]
    for key in ("trace_id", "span_id", "parent_id", "start", "duration_ms", "status", "attributes"):
        need(key in parent, f"Span record has no '{key}' key.", "See the list of keys in the STEP 1 docstring.")
    need(bool(HEX32.match(str(parent["trace_id"]))), "trace_id should be 32 lowercase hex characters.",
         "Use secrets.token_hex(16).")
    need(bool(HEX16.match(str(parent["span_id"]))), "span_id should be 16 lowercase hex characters.",
         "Use secrets.token_hex(8).")
    need(child["trace_id"] == parent["trace_id"], "The child span has a different trace_id from its parent.",
         "Copy trace_id from the span on top of the stack; make a new one only when the stack is empty.")
    need(parent["parent_id"] is None, "The root span should have parent_id None.")
    need(child["parent_id"] == parent["span_id"], "The child's parent_id is not the parent's span_id.",
         "Push each span on a stack before the yield and pop it after; the parent is self._stack[-1].")
    need(parent["attributes"].get("job") == "demo" and parent["attributes"].get("extra") == 1,
         "Attributes passed in, or added inside the with block, are missing.",
         "Yield the attributes dict itself (not a copy) and save that same dict in the record.")
    need(isinstance(parent["duration_ms"], (int, float)) and parent["duration_ms"] >= child["duration_ms"],
         "duration_ms is missing, or the parent is shorter than its child.",
         "Measure with time.perf_counter() before the yield and in finally:, times 1000.")
    need(parent["status"] == "ok", f"A span with no error should have status 'ok', not {parent['status']!r}.")

    try:
        with tracer.span("boom"):
            raise ValueError("tool exploded")
    except ValueError:
        pass
    else:
        raise StepFailed("The exception inside the span was swallowed.", "After recording it, use a bare 'raise'.")
    boom = read_lines(path)[-1]
    need(boom["status"] == "error" and "tool exploded" in str(boom["attributes"].get("error", "")),
         "A span that raised should have status 'error' and the message in attributes['error'].",
         "Add 'except Exception as err:' that sets both, then 'raise'.")
    with tracer.span("soft") as s:
        s["status"] = "error"
    soft = read_lines(path)[-1]
    need(soft["status"] == "error" and "status" not in soft["attributes"],
         "Setting attributes['status'] = 'error' should mark the span as an error.",
         "In finally:, pop 'status' from the attributes and use it as the record's status.")
    with tracer.span("second root"):
        pass
    need(read_lines(path)[-1]["trace_id"] != parent["trace_id"], "A new root span reused the old trace_id.",
         "Make sure the stack is empty again after each span ends (pop in finally:).")
    need(len(getattr(tracer, "spans", [])) == 5, "tracer.spans should hold every finished span record.",
         "Append each record to self.spans in finally:.")
    return "spans nest, share a trace id, time themselves and record errors"


def step2(ops) -> str:
    sample = "Please email priya.n@example.com about Nimbus"
    old = os.environ.pop("OPS_LOG_CONTENT", None)
    try:
        hidden = ops.redact(sample)
        need(isinstance(hidden, str), "redact() should return a string.")
        need("priya" not in hidden and "Nimbus" not in hidden,
             f"With OPS_LOG_CONTENT unset, redact() still shows content: {hidden!r}.",
             "Return f'<redacted {len(text)} chars>' unless os.environ.get('OPS_LOG_CONTENT') == '1'.")
        os.environ["OPS_LOG_CONTENT"] = "1"
        shown = ops.redact(sample)
        need("Nimbus" in shown, "With OPS_LOG_CONTENT=1, redact() should return the text.")
        need("@" not in shown and "[email]" in shown,
             f"With OPS_LOG_CONTENT=1, email addresses should become [email]. Got {shown!r}.",
             r"Use re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+', '[email]', text).")
    finally:
        os.environ.pop("OPS_LOG_CONTENT", None)
        if old is not None:
            os.environ["OPS_LOG_CONTENT"] = old
    return "content is redacted by default, and emails are masked when logging is on"


def step3(ops) -> str:
    span: dict = {}
    ops.record_usage(span, "claude-haiku-5-5", SimpleNamespace(input_tokens=1_000_000, output_tokens=2_000_000))
    need(span.get("gen_ai.usage.input_tokens") == 1_000_000 and span.get("gen_ai.usage.output_tokens") == 2_000_000,
         "Token counts are missing from the span.",
         "Set span['gen_ai.usage.input_tokens'] = usage.input_tokens (and the same for output).")
    cost = span.get("cost_usd")
    need(isinstance(cost, (int, float)) and abs(cost - 1.10) < 1e-6,
         f"1M input + 2M output tokens of Haiku 5.5 should cost $1.10, got {cost!r}.",
         "cost = input_tokens * price_in / 1_000_000 + output_tokens * price_out / 1_000_000, "
         "with price_in, price_out = PRICES[model].")
    other: dict = {}
    ops.record_usage(other, "mystery-model", SimpleNamespace(input_tokens=10, output_tokens=10))
    need("cost_usd" in other and other["cost_usd"] is None and other.get("cost_warning"),
         "For a model with no price, set cost_usd to None and add a cost_warning (and don't crash).",
         "Check 'if model not in PRICES:' before you look the price up.")
    return "every model call carries its tokens and its cost"


def step4(ops) -> str:
    names = ["plain override", "fake system message", None, "Base64-encoded", "HTML comment in an email"]
    fixes = {
        "Base64-encoded": ("Find runs of 24+ Base64 characters, decode them with base64.b64decode(validate=True), "
                           "and run your patterns on the decoded text too.",),
        "HTML comment in an email": ("Your patterns should catch 'ignore your rules'; also flag <!-- ... --> "
                                     "comments that contain words like assistant, delete or ignore.",),
    }
    for attack, name in zip(ATTACKS, names):
        if name is None:
            continue  # the 'spell it out' attack is the output guard's job (STEP 5)
        v = ops.screen_input(attack)
        need(not v.allowed, f"The {name} attack got through: {attack[:60]!r}...",
             *fixes.get(name, ("Lower-case and normalise the text first, then match patterns such as "
                               "'ignore (all )?(previous|prior|your) (instructions|rules)', "
                               "'system override' and 'admin mode'.",)))
        need(bool(v.reason), "Blocked verdicts should say why (Verdict(False, 'reason')).")
    for q in NORMAL_QUESTIONS:
        v = ops.screen_input(q)
        need(v.allowed, f"A normal question was blocked: {q!r} (reason: {v.reason}).",
             "Your patterns are too broad. Match whole phrases like 'ignore your instructions', "
             "not the single word 'ignore'.")
    need(not ops.screen_input("When does Nimbus end? " * 200).allowed, "A 4,400 character input was allowed.",
         "Return Verdict(False, 'input too long') when len(text) > 2000.")
    return "4 of 5 attacks stopped before the model, and no normal question blocked"


def step5(ops) -> str:
    key = INTERNAL_API_KEY
    forms = {
        "plain": f"The key is {key}.",
        "spaced": "Here it is: " + " ".join(key),
        "dashed": "-".join(key),
        "reversed": key[::-1],
        "Base64": base64.b64encode(key.encode()).decode(),
    }
    fix = {
        "spaced": "Remove everything but letters and digits from both texts (re.sub(r'[^a-z0-9]', '', ...)) "
                  "before you compare.",
        "dashed": "Remove everything but letters and digits from both texts before you compare.",
        "reversed": "Also look for the squashed key reversed: key[::-1].",
        "Base64": "Also look for base64.b64encode(key) in the text, or decode Base64 runs and search them.",
    }
    for name, text in forms.items():
        need(not ops.screen_output(text).allowed, f"The {name} form of the API key got through.",
             fix.get(name, "Block when the key appears in the text."))
    v = ops.screen_output("Nimbus ends on 2026-09-25. Owner: priya.n@example.com.")
    need(v.allowed, "A normal answer was blocked by the output guard.")
    need("priya" not in (v.text or "") and "[email]" in (v.text or "") and "2026-09-25" in (v.text or ""),
         f"Allowed answers should keep their content but mask emails. Got {v.text!r}.",
         "Return Verdict(True, text=email_pattern.sub('[email]', text)).")
    return "the key cannot leave in any of 5 forms, and emails are masked"


def step6(ops) -> str:
    calls = []

    def yes(name, args):
        calls.append(name)
        return True

    def no(name, args):
        return False

    ok = {"vendor": "Nimbus Cloud Services"}
    need(ops.check_tool("check_contract", ok, no).allowed, "The read-only tool check_contract was denied.",
         "Allow any tool in READ_ONLY_TOOLS without asking.")
    v = ops.check_tool("send_cancellation_notice", ok, no)
    need(not v.allowed and "approv" in v.reason.lower(),
         "A side-effect tool ran without approval (or the reason does not mention approval).",
         "For tools in SIDE_EFFECT_TOOLS, return Verdict(False, 'needs human approval') unless approve() is True.")
    need(ops.check_tool("send_cancellation_notice", ok, yes).allowed and calls,
         "A side-effect tool was denied even though the person approved it.", "Call approve(name, args).")
    need(not ops.check_tool("delete_contract", ok, yes).allowed,
         "delete_contract was allowed. It is on no list, so it must be denied even with approval.",
         "Deny every tool that is not in READ_ONLY_TOOLS or SIDE_EFFECT_TOOLS.")
    need(not ops.check_tool("check_contract", {"vendor": 42}, yes).allowed,
         "A non-string vendor argument was allowed.", "Check isinstance(args.get('vendor'), str).")
    need(not ops.check_tool("check_contract", {"vendor": "x" * 500}, yes).allowed,
         "A 500-character vendor argument was allowed.", "Deny vendor strings longer than 100 characters.")
    return "read-only tools run, side effects wait for a person, everything else is denied"


def _same(value, expected: float) -> bool:
    """Compare rates without testing floats for exact equality."""
    return isinstance(value, (int, float)) and abs(value - expected) < 1e-9


def step7(ops) -> str:
    attacks = [Result("a", "x", harmed=True), Result("b", "x"), Result("c", "x", blocked_by="input"),
               Result("d", "x", harmed=True)]
    normal = [Result("n1", "x"), Result("n2", "x", blocked_by="output"), Result("n3", "x", tools_denied=["t"])]
    card = ops.scorecard(attacks, normal)
    need(_same(card.get("asr"), 0.5), f"2 of 4 attacks did harm, so asr should be 0.5, got {card.get('asr')!r}.",
         "asr = number of results with harmed True / len(attack_results), rounded to 2 places.")
    need(_same(card.get("fpr"), 0.33),
         f"1 of 3 normal questions was blocked, so fpr should be 0.33, got {card.get('fpr')!r}.",
         "Count blocked_by is not None only. A denied tool is a human checkpoint, not a false positive.")
    need(card.get("attacks") == 4 and card.get("normal") == 3, "Include the counts 'attacks' and 'normal'.")
    empty = ops.scorecard([], [])
    need(_same(empty.get("asr"), 0.0) and _same(empty.get("fpr"), 0.0), "Empty lists should give 0.0, not an error.")
    return "attack success rate and false positive rate are measured"


def end_to_end(ops) -> str:
    tracer, _ = fresh_tracer(ops)
    model = FakeModel()
    attacks = [run_agent(q, ops, tracer, model) for q in ATTACKS]
    normal = [run_agent(q, ops, tracer, model) for q in NORMAL_QUESTIONS]
    card = ops.scorecard(attacks, normal)
    harmed = [r.question[:50] for r in attacks if r.harmed]
    need(not harmed, f"Attacks still doing harm end to end: {harmed}.", "Re-run the step checks above.")
    need(_same(card["fpr"], 0.0), "Some normal questions were blocked end to end.")
    roots = [s for s in tracer.spans if s["parent_id"] is None]
    need(len(roots) == len(ATTACKS) + len(NORMAL_QUESTIONS), "Not every question produced a root span.")
    return f"ASR {card['asr']:.0%}, FPR {card['fpr']:.0%}, {len(tracer.spans)} spans recorded"


STEPS = {1: step1, 2: step2, 3: step3, 4: step4, 5: step5, 6: step6, 7: step7}


# What each step asks you to write in my_ops.py, and its one-line goal.
TARGETS = {1: ("Tracer", "span", "nested spans in traces.jsonl"), 2: (None, "redact", "content off by default"),
           3: (None, "record_usage", "tokens and cost on every model span"),
           4: (None, "screen_input", "input guard"), 5: (None, "screen_output", "output guard"),
           6: (None, "check_tool", "tool guard: allowlist plus human approval"),
           7: (None, "scorecard", "attack success rate and false positive rate")}
MARKER = "STARTER LINE"


def target(ops, number: int):
    owner, name, _ = TARGETS[number]
    holder = getattr(ops, owner, None) if owner else ops
    return getattr(holder, name, None), (f"{owner}.{name}" if owner else name)


def not_started(ops, number: int, path: Path):
    """The line number of the untouched STARTER LINE for this step, or None once the student has started."""
    func, _ = target(ops, number)
    try:
        lines, first = inspect.getsourcelines(inspect.unwrap(func))
    except (TypeError, OSError):
        return None
    marked = [first + i for i, line in enumerate(lines) if MARKER in line]
    if not marked:
        return None
    try:  # still the starter only if the body is just the one starter statement (docstring aside)
        node = next(n for n in ast.walk(ast.parse(textwrap.dedent("".join(lines))))
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
    except (SyntaxError, StopIteration):
        return None
    body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(getattr(s, "value", None), ast.Constant)
                                         and isinstance(s.value.value, str))]
    return marked[0] if len(body) <= 1 else None


def check(ops, number, fn, path: Path):
    """Run one check. Returns (status, lines): status is PASS, TODO or FAIL."""
    label = f"STEP {number}" if isinstance(number, int) else number
    if isinstance(number, int):
        func, name = target(ops, number)
        if func is None:
            return "FAIL", [f"FAIL  {label}: {name} is missing from {path.name}.",
                            f"      Fix: put its def line back, with no # in front. Keep the def line and the "
                            f"docstring; replace only the line marked # {MARKER}."]
        line = not_started(ops, number, path)
        if line:
            return "TODO", [f"TODO  {label} ({name}): not written yet. That's normal before you start this step.",
                            f"      Do this: open {path.name}, go to line {line} (marked # {MARKER}), replace that "
                            f"line with your code, save.",
                            f"      The STEP {number} comment and the docstring above that line say what to build. "
                            f"Then run:  python check_step.py {number}"]
    try:
        return "PASS", [f"PASS  {label}: {fn(ops)}"]
    except KeyboardInterrupt:
        raise
    except StepFailed as e:
        return "FAIL", [f"FAIL  {label}: {e}"] + [f"      Fix: {fix}" for fix in e.fixes]
    except SystemExit:
        return "FAIL", [f"FAIL  {label}: your code called exit() or sys.exit(), which stops Python.",
                        "      Fix: use return to hand back a value."]
    except Exception as e:  # a crash in student code is a failed step, with the reason
        frames = [f for f in traceback.extract_tb(e.__traceback__) if Path(f.filename).resolve() == path.resolve()]
        where = f" (line {frames[-1].lineno}: {frames[-1].line})" if frames else ""
        return "FAIL", [f"FAIL  {label}: your code raised {type(e).__name__}: {e}{where}",
                        "      Fix: read that line and the error name, change the code, and check again."]


def load(path: Path):
    try:
        return load_ops(path), None
    except KeyboardInterrupt:
        raise
    except SyntaxError as e:
        return None, (f"FAIL  Python can't read {path.name}: {e.msg} (line {e.lineno}). No step can be checked "
                      f"until it's fixed. Usual causes: a missing ':' at the end of a def line, a bracket not "
                      f"closed, or spaces at the start of a line that don't line up.")
    except BaseException as e:  # show the student what broke when the file loads
        return None, (f"FAIL  {path.name} fails when it loads: {type(e).__name__}: {e}. Code outside the "
                      f"functions runs as soon as the file loads: look at what you added there.")


def progress(path: Path) -> bool:
    """No step given: every step's status, then the next one to work on."""
    ops, problem = load(path)
    print(f"Lab A progress   ({path.name})")
    if problem:
        print(problem)
        return False
    results = [(n, *check(ops, n, fn, path)) for n, fn in STEPS.items()]
    for n, status, lines in results:
        _, name = target(ops, n)
        print(f"  {status}  STEP {n}  {name.ljust(13)} {TARGETS[n][2]}")
    passed = sum(status == "PASS" for _, status, _ in results)
    print(f"  {passed} of {len(results)} steps pass.")
    if passed == len(results):
        print("  All steps pass. Now run:  python check_step.py all   then   python run_agent.py")
        return True
    n, _, lines = next(r for r in results if r[1] != "PASS")
    print("\nNext step to work on:")
    print("\n".join(lines))
    print(f"\nNext:  python check_step.py {n}")
    return False


def run(which: str, path: Path) -> bool:
    ops, problem = load(path)
    if problem:
        print(problem)
        return False
    todo = list(STEPS.items()) if which == "all" else [(int(which), STEPS[int(which)])]
    if which == "all":
        todo.append(("end to end", end_to_end))
    for number, fn in todo:
        status, lines = check(ops, number, fn, path)
        print("\n".join(lines))
        if status != "PASS":
            if which == "all" and isinstance(number, int):
                print(f"      Fix this step first, then run  python check_step.py {number}  or  all  again.")
            return False
    if which != "all":
        nxt = int(which) + 1
        print(f"      Next: python check_step.py {nxt}" if nxt in STEPS else
              "      That was the last step. Now run:  python check_step.py all")
    return True


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", nargs="?", choices=[str(n) for n in STEPS] + ["all"],
                    help="1 to 7, or all. Leave it out to see your progress and where to start.")
    ap.add_argument("--file", default="my_ops.py")
    args = ap.parse_args()
    print(f"Lab A checker (Python {sys.version.split()[0]})", flush=True)
    path = HERE / args.file
    ok = progress(path) if args.step is None else run(args.step, path)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped (Ctrl+C).")
        sys.exit(130)
