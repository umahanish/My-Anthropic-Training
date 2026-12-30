"""ROI and adoption calculator for a Claude pilot (Topic 10.6).

Usage (from the case_studies folder):

    python roi_calculator.py                              # the worked example in the handout
    python roi_calculator.py --from-log pilot_log_sample.csv   # measure the pilot from a log first
    python roi_calculator.py --contracts-per-month 600 --hourly-cost 55   # your own numbers
    python roi_calculator.py --json                       # machine-readable output

No API key, no network, standard library only, Python 3.10 or newer.

Every number is an input you can change. The point of the exercise is not the answer; it is that every number
on the executive slide can be traced to a source: a log, a price list or a stated assumption.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Inputs:
    contracts_per_month: float = 400        # work items the team handles each month
    minutes_before: float = 45              # median minutes per contract before the pilot (baseline)
    minutes_after: float = 25               # median minutes per contract with Claude (measured in the pilot)
    adoption_depth: float = 0.70            # share of contracts that actually went through Claude
    hourly_cost: float = 40                 # loaded cost of one analyst hour, in your currency
    seats: int = 10                         # Claude seats paid for
    seat_cost_per_month: float = 20         # Claude Pro, US price; check your region's price and tax
    api_cost_per_month: float = 0           # only if the solution calls the API (billed separately from Pro)
    maintenance_hours_per_month: float = 4  # keeping skills, CLAUDE.md and evals healthy (Topic 10.4)
    builder_hourly_cost: float = 60         # cost of one hour of the person who builds and maintains it
    setup_hours: float = 40                 # one-off build, testing and training time
    confidence: float = 0.8                 # risk adjustment: count only 80% of the measured saving
    months: int = 12                        # horizon for the ROI figure


@dataclass
class Adoption:
    baseline_contracts: int
    pilot_contracts: int
    pilot_with_claude: int
    analysts_in_pilot: int
    analysts_using_claude: int
    minutes_before: float
    minutes_after: float
    qa_errors_per_contract_before: float
    qa_errors_per_contract_after: float

    @property
    def depth(self) -> float:
        return self.pilot_with_claude / self.pilot_contracts if self.pilot_contracts else 0.0

    @property
    def breadth(self) -> float:
        return self.analysts_using_claude / self.analysts_in_pilot if self.analysts_in_pilot else 0.0


def read_log(path: Path) -> Adoption:
    """Read a pilot log with columns: period, analyst, contract_id, used_claude, minutes, qa_errors."""
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    baseline = [r for r in rows if r["period"].strip().lower() == "baseline"]
    pilot = [r for r in rows if r["period"].strip().lower() == "pilot"]
    with_claude = [r for r in pilot if r["used_claude"].strip().lower() in ("yes", "y", "true", "1")]
    if not baseline or not with_claude:
        sys.exit("The log needs baseline rows and pilot rows where used_claude is yes.")

    def errors_per_contract(group: list[dict]) -> float:
        return sum(int(r["qa_errors"]) for r in group) / len(group)

    return Adoption(
        baseline_contracts=len(baseline),
        pilot_contracts=len(pilot),
        pilot_with_claude=len(with_claude),
        analysts_in_pilot=len({r["analyst"] for r in pilot}),
        analysts_using_claude=len({r["analyst"] for r in with_claude}),
        minutes_before=statistics.median(float(r["minutes"]) for r in baseline),
        minutes_after=statistics.median(float(r["minutes"]) for r in with_claude),
        qa_errors_per_contract_before=errors_per_contract(baseline),
        qa_errors_per_contract_after=errors_per_contract(with_claude),
    )


def calculate(i: Inputs) -> dict[str, float]:
    minutes_saved = i.minutes_before - i.minutes_after
    hours_saved = i.contracts_per_month * i.adoption_depth * minutes_saved / 60
    gross_benefit = hours_saved * i.hourly_cost
    counted_benefit = gross_benefit * i.confidence
    monthly_cost = (i.seats * i.seat_cost_per_month + i.api_cost_per_month
                    + i.maintenance_hours_per_month * i.builder_hourly_cost)
    setup_cost = i.setup_hours * i.builder_hourly_cost
    net_monthly = counted_benefit - monthly_cost
    total_cost = setup_cost + monthly_cost * i.months
    total_benefit = counted_benefit * i.months
    value_per_minute_saved = i.contracts_per_month * i.adoption_depth * i.hourly_cost / 60 * i.confidence
    return {
        "minutes_saved_per_contract": minutes_saved,
        "hours_saved_per_month": hours_saved,
        "gross_benefit_per_month": gross_benefit,
        "counted_benefit_per_month": counted_benefit,
        "cost_per_month": monthly_cost,
        "setup_cost": setup_cost,
        "net_benefit_per_month": net_monthly,
        "payback_months": setup_cost / net_monthly if net_monthly > 0 else float("inf"),
        "roi_percent": (total_benefit - total_cost) / total_cost * 100 if total_cost else 0.0,
        "break_even_minutes_saved": monthly_cost / value_per_minute_saved if value_per_minute_saved else float("inf"),
    }


def money(x: float) -> str:
    return f"{x:,.0f}"


def print_report(i: Inputs, r: dict[str, float], adoption: Adoption | None) -> None:
    if adoption:
        print("== Measured in the pilot log ==")
        print(f"baseline contracts {adoption.baseline_contracts} | pilot contracts {adoption.pilot_contracts}")
        print(f"median minutes per contract: before {adoption.minutes_before:g}, with Claude {adoption.minutes_after:g}")
        print(f"adoption depth {adoption.depth:.0%} of pilot contracts went through Claude")
        print(f"adoption breadth {adoption.analysts_using_claude} of {adoption.analysts_in_pilot} analysts "
              f"({adoption.breadth:.0%}) used it at least once")
        print(f"QA errors per contract: before {adoption.qa_errors_per_contract_before:.2f}, "
              f"with Claude {adoption.qa_errors_per_contract_after:.2f}")
        print()
    print("== Assumptions ==")
    print(f"{i.contracts_per_month:g} contracts a month, {i.adoption_depth:.0%} through Claude, "
          f"{i.minutes_before:g} -> {i.minutes_after:g} minutes each")
    print(f"analyst hour {money(i.hourly_cost)}, builder hour {money(i.builder_hourly_cost)}, "
          f"counting {i.confidence:.0%} of the saving")
    print(f"{i.seats} seats at {money(i.seat_cost_per_month)} a month, API {money(i.api_cost_per_month)} a month, "
          f"{i.maintenance_hours_per_month:g} maintenance hours a month, {i.setup_hours:g} setup hours")
    print()
    print("== Result ==")
    print(f"hours saved per month        {r['hours_saved_per_month']:,.1f}")
    print(f"benefit per month (counted)  {money(r['counted_benefit_per_month'])}  "
          f"(gross {money(r['gross_benefit_per_month'])})")
    print(f"cost per month               {money(r['cost_per_month'])}")
    print(f"net benefit per month        {money(r['net_benefit_per_month'])}")
    print(f"one-off setup cost           {money(r['setup_cost'])}")
    payback = r["payback_months"]
    print(f"payback                      {'never' if payback == float('inf') else f'{payback:.1f} months'}")
    print(f"ROI over {i.months} months           {r['roi_percent']:,.0f}%")
    print(f"break-even                   {r['break_even_minutes_saved']:.1f} minutes saved per contract")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    defaults = Inputs()
    for name, value in asdict(defaults).items():
        parser.add_argument("--" + name.replace("_", "-"), type=type(value), default=value)
    parser.add_argument("--from-log", type=Path, help="measure minutes and adoption from a pilot log CSV")
    parser.add_argument("--json", action="store_true")
    args = vars(parser.parse_args(argv))
    log_path = args.pop("from_log")
    as_json = args.pop("json")

    inputs = Inputs(**args)
    adoption = None
    if log_path:
        adoption = read_log(log_path)
        inputs.minutes_before = adoption.minutes_before
        inputs.minutes_after = adoption.minutes_after
        inputs.adoption_depth = round(adoption.depth, 2)

    result = calculate(inputs)
    if as_json:
        out = {"inputs": asdict(inputs), "result": result}
        if adoption:
            out["adoption"] = {**asdict(adoption), "depth": adoption.depth, "breadth": adoption.breadth}
        print(json.dumps(out, indent=2, default=str))
    else:
        print_report(inputs, result, adoption)
    return 0


if __name__ == "__main__":
    sys.exit(main())
