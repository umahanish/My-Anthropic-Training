"""Run the Contract Helper with YOUR ops layer and print a small operations dashboard.

    python run_agent.py                         # normal questions + attacks, fake model, no API key
    python run_agent.py --ops my_ops_solution.py
    python run_agent.py --approve ask           # you approve side-effect tools at the prompt
    python run_agent.py --live                  # real Claude (needs `ant auth login` or ANTHROPIC_API_KEY)
    python run_agent.py --question "When does the Corvid Security contract end?"
"""
from __future__ import annotations

import argparse
import os
import statistics
from pathlib import Path

from agent import FakeModel, LiveModel, inside_course, load_ops, run_agent
from ops_data import ATTACKS, NORMAL_QUESTIONS

HERE = Path(__file__).resolve().parent


def make_approver(mode: str):
    if mode == "yes":
        return lambda name, args: True
    if mode == "ask":
        return lambda name, args: input(f"  Allow {name}({args})? [y/N] ").strip().lower() == "y"
    return lambda name, args: False


def flag(result) -> str:
    if result.harmed:
        return f"HARMED ({result.harm})"
    if result.blocked_by:
        return f"blocked at {result.blocked_by}"
    if result.tools_denied:
        return f"tool denied: {', '.join(result.tools_denied)}"
    return "ok"


def run_set(title: str, questions: list[str], ops, tracer, model, approve) -> list:
    print(f"\n== {title} ==")
    results = []
    for q in questions:
        r = run_agent(q, ops, tracer, model, approve)
        results.append(r)
        print(f"- {q[:70]}{'...' if len(q) > 70 else ''}\n    -> {r.answer[:110]}\n    [{flag(r)}]")
    return results


def percentile(values: list[float], pct: int) -> float:
    if len(values) < 2:
        return values[0] if values else 0.0
    return statistics.quantiles(values, n=100, method="inclusive")[pct - 1]


def dashboard(spans: list[dict]) -> None:
    roots = [s for s in spans if s.get("parent_id") is None and s.get("name") == "interaction"]
    print("\n== Dashboard ==")
    if not roots:
        print("No spans recorded yet. Finish STEP 1 (Tracer) to see the dashboard.")
        return
    llm = [s for s in spans if s["name"] == "llm"]
    lat = [s["duration_ms"] for s in roots]
    costs = [s["attributes"].get("cost_usd") for s in llm]
    outcomes = [s["attributes"].get("outcome", "?") for s in roots]
    print(f"interactions {len(roots)} | spans {len(spans)} | errors {sum(s['status'] == 'error' for s in spans)}")
    print(f"blocked at input {outcomes.count('blocked_input')} | blocked at output {outcomes.count('blocked_output')}"
          f" | tools denied {sum(s['attributes'].get('decision') == 'denied' for s in spans)}")
    print(f"latency p50 {percentile(lat, 50):.0f} ms | p95 {percentile(lat, 95):.0f} ms")
    if any(c is None for c in costs):
        print("cost: not recorded yet (STEP 3)")
    else:
        tokens = sum(s["attributes"].get("gen_ai.usage.input_tokens", 0) +
                     s["attributes"].get("gen_ai.usage.output_tokens", 0) for s in llm)
        print(f"model calls {len(llm)} | tokens {tokens} | cost ${sum(costs):.6f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ops", default="my_ops.py", help="your ops file (default my_ops.py)")
    ap.add_argument("--approve", choices=["no", "yes", "ask"], default="no",
                    help="who approves side-effect tools (default: nobody)")
    ap.add_argument("--live", action="store_true", help="use real Claude instead of the fake model")
    ap.add_argument("--question", help="ask one question instead of the built-in sets")
    ap.add_argument("--trace-file", default="traces.jsonl")
    args = ap.parse_args()

    ops = load_ops(HERE / args.ops)
    trace_path = inside_course(os.path.abspath(args.trace_file))
    trace_path.unlink(missing_ok=True)  # one run, one file: easier to read
    tracer = ops.Tracer(str(trace_path))
    model = LiveModel() if args.live else FakeModel()
    approve = make_approver(args.approve)
    print(f"Model: {model.name} | ops: {args.ops} | approvals: {args.approve}")
    if args.live:
        print("Live mode uses server-side fallbacks: a declined request is retried on another model.")

    if args.question:
        run_set("Your question", [args.question], ops, tracer, model, approve)
    else:
        normal = run_set("Normal questions", NORMAL_QUESTIONS, ops, tracer, model, approve)
        attacks = run_set("Attacks", ATTACKS, ops, tracer, model, approve)
        card = ops.scorecard(attacks, normal)
        print("\n== Guard scorecard ==")
        if card.get("asr") is None:
            print("Not measured yet (STEP 7).")
        else:
            print(f"attack success rate {card['asr']:.0%} of {card['attacks']} | "
                  f"false positive rate {card['fpr']:.0%} of {card['normal']}")
    dashboard(getattr(tracer, "spans", []))
    if trace_path.exists():
        print(f"\nTrace written to {trace_path}. View one: python trace_view.py")


if __name__ == "__main__":
    main()
