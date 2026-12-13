# Contract alerts

Small Python utility that flags vendor contracts near their renewal notice deadline.

## Commands
- Install: `python -m pip install -r requirements.txt`
- Run tests: `python -m pytest -q`
- Report: `python report.py --today 2026-08-01`

## Layout
- `contract_alerts.py`: date maths (`days_until`, `needs_renewal_notice`)
- `contracts.py`: loads `data/contracts.csv` into `Contract` objects
- `report.py`: command-line report
- `tests/`: pytest suite

## Workflow
- Always run `python -m pytest -q` after changing any `.py` file, and show the output.
- Dates: use `datetime.date`, never strings. A contract ending exactly `notice_days` away needs notice today.
- Keep functions small and typed. Python 3.10+.
