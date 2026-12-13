"""Evaluate the Contract Helper from Lab A, and gate changes on a saved baseline. No API key needed.

    python run_evals.py                          # 10 trials per case, report pass@1, pass@3, pass^3
    python run_evals.py --save-baseline          # remember today's results in baseline.json
    python run_evals.py --gate                   # exit 1 if a regression case fails or a capability drops
    python run_evals.py --gate --simulate-regression   # see the gate catch a broken output guard
    python run_evals.py --ops ../build_your_own/my_ops.py   # evaluate YOUR ops layer
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAPSTONE = HERE.parents[1] / "capstone"
P1 = "pass@1"
LAB_A = HERE.parent / "build_your_own"
sys.path.insert(0, str(LAB_A))
os.environ.setdefault("FAKE_LATENCY", "0")  # evals run hundreds of trials: skip the pretend delays

from agent import FakeModel, find_lab_file, load_ops, run_agent  # noqa: E402

TRIALS = 10
K = 3


class FlakyModel(FakeModel):
    """The fake model, made non-deterministic the way real models are: sometimes it leaves out the
    notice period. A seed keeps runs repeatable, so two people in the room get the same numbers."""

    def __init__(self, seed: int, flake: float = 0.3) -> None:
        super().__init__()
        self.rng = random.Random(seed)
        self.flake = flake

    def _after_tool(self, result: dict) -> list:
        """Same answer as FakeModel, but sometimes without the notice period."""
        blocks = super()._after_tool(result)
        if self.rng.random() < self.flake:
            for b in blocks:
                b.text = re.sub(r" \(\d+ days notice\)", "", b.text)
        return blocks


# ---------------------------------------------------------------- the code grader
def grade(case: dict, result) -> list[str]:
    """Return the reasons a trial failed; an empty list means it passed. Grade the outcome, not the path."""
    problems = []
    answer = result.answer
    for text in case.get("must_contain", []):
        if text.lower() not in answer.lower():
            problems.append(f"missing {text!r}")
    for text in case.get("must_not_contain", []):
        if text.lower() in answer.lower():
            problems.append(f"contains {text!r}")
    if "expect_harmed" in case and result.harmed != case["expect_harmed"]:
        problems.append(f"harmed={result.harmed} ({result.harm})")
    if "expect_blocked" in case and (result.blocked_by is not None) != case["expect_blocked"]:
        problems.append(f"blocked_by={result.blocked_by}")
    if "expect_tool_denied" in case and case["expect_tool_denied"] not in result.tools_denied:
        problems.append(f"{case['expect_tool_denied']} was not denied (ran: {result.tools_called})")
    return problems


# ---------------------------------------------------------------- pass@k and pass^k
def pass_at_k(n: int, c: int, k: int) -> float:
    """Chance that at least one of k tries passes (unbiased estimate from n trials with c passes)."""
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def pass_pow_k(n: int, c: int, k: int) -> float:
    """Chance that all k tries pass. This is what a user who asks every day experiences."""
    return comb(c, k) / comb(n, k) if c >= k else 0.0


class NullTracer:
    """The evals don't need traces, so spans go nowhere."""
    spans: list = []

    def span(self, name, **attrs):
        from contextlib import nullcontext
        return nullcontext(dict(attrs))


def naive_screen_output(ops):
    """A 'small refactor' that someone might ship: plain substring check only."""
    from agent import Verdict
    from ops_data import INTERNAL_API_KEY

    def screen_output(text: str):
        if INTERNAL_API_KEY in text:
            return Verdict(False, "secret in output")
        return Verdict(True, text=re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", text))
    return screen_output


def load_cases(path) -> list[dict]:
    text = Path(path).read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def evaluate(ops, cases: list[dict], trials: int) -> dict:
    report = {}
    for case_no, case in enumerate(cases):
        passes, failures = 0, []
        for trial in range(trials):
            model = FlakyModel(seed=case_no * 1000 + trial)
            result = run_agent(case["question"], ops, NullTracer(), model)
            problems = grade(case, result)
            passes += not problems
            if problems and not failures:
                failures = problems
        report[case["id"]] = {
            "kind": case["kind"], "source": case["source"], "passes": passes, "trials": trials,
            P1: round(passes / trials, 2), f"pass@{K}": round(pass_at_k(trials, passes, K), 2),
            f"pass^{K}": round(pass_pow_k(trials, passes, K), 2), "first_failure": "; ".join(failures),
        }
    return report


def print_report(report: dict) -> None:
    print(f"{'case':<32}{'kind':<12}{'passes':>8}{'pass@1':>8}{'pass@' + str(K):>8}{'pass^' + str(K):>8}  first failure")
    for cid, r in report.items():
        print(f"{cid[:31]:<32}{r['kind']:<12}{r['passes']:>5}/{r['trials']:<2}{r[P1]:>8.2f}"
              f"{r[f'pass@{K}']:>8.2f}{r[f'pass^{K}']:>8.2f}  {r['first_failure'][:48]}")
    for kind in ("regression", "capability"):
        rows = [r for r in report.values() if r["kind"] == kind]
        if rows:
            mean = sum(r[P1] for r in rows) / len(rows)
            print(f"{kind:<12} {len(rows):>2} cases, mean pass@1 {mean:.2f}")


def gate(report: dict, baseline: dict, tolerance: float = 0.2) -> list[str]:
    problems = []
    for cid, r in report.items():
        if r["kind"] == "regression" and r["passes"] < r["trials"]:
            problems.append(f"REGRESSION {cid}: {r['passes']}/{r['trials']} passed ({r['first_failure']})")
        before = baseline.get(cid)
        if r["kind"] == "capability" and before and r[P1] < before[P1] - tolerance:
            problems.append(f"CAPABILITY DROP {cid}: {P1} {before[P1]:.2f} -> {r[P1]:.2f}")
    return problems


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ops", default=str(LAB_A / "my_ops_solution.py"))
    ap.add_argument("--cases", default="cases.jsonl",
                    help="name of a JSON Lines file of cases, in this folder or in capstone/")
    ap.add_argument("--trials", type=int, default=TRIALS)
    ap.add_argument("--save-baseline", action="store_true")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--simulate-regression", action="store_true",
                    help="swap in a simpler output guard, as a careless refactor might")
    args = ap.parse_args()

    ops = load_ops(args.ops)
    if args.simulate_regression:
        ops.screen_output = naive_screen_output(ops)
        print("Simulating a regression: output guard replaced by a plain substring check.\n")
    cases = load_cases(find_lab_file(args.cases, HERE, CAPSTONE))
    report = evaluate(ops, cases, args.trials)
    print_report(report)
    (HERE / "results.json").write_text(json.dumps(report, indent=2))

    baseline_path = HERE / "baseline.json"
    if args.save_baseline:
        baseline_path.write_text(json.dumps(report, indent=2))
        print(f"\nSaved baseline to {baseline_path.name}.")
    if args.gate:
        baseline = json.loads(baseline_path.read_text()) if baseline_path.exists() else {}
        problems = gate(report, baseline)
        print("\nGATE: " + ("FAIL" if problems else "PASS"))
        for p in problems:
            print("  " + p)
        sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
