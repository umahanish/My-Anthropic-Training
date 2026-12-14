"""Print the contracts that need a renewal notice.

    python report.py                  # uses today's date
    python report.py --today 2026-08-01
"""
import argparse
from datetime import date

from contract_alerts import days_until, needs_renewal_notice
from contracts import load_contracts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()

    due = [c for c in load_contracts() if needs_renewal_notice(c.end_date, c.notice_days, args.today)]
    print(f"Contracts needing a renewal notice on {args.today}: {len(due)}")
    for contract in sorted(due, key=lambda c: c.end_date):
        left = days_until(contract.end_date, args.today)
        print(f"  {contract.vendor:<26} ends {contract.end_date}  ({left} days)  owner: {contract.owner}")


if __name__ == "__main__":
    main()
