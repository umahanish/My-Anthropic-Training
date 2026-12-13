"""Load the vendor contract register from data/contracts.csv."""
import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "contracts.csv"


@dataclass(frozen=True)
class Contract:
    vendor: str
    service: str
    end_date: date
    notice_days: int
    annual_cost: int
    owner: str


def load_contracts(path: Path = DATA_FILE) -> list[Contract]:
    """Read every row of the CSV register into Contract objects."""
    with open(path, newline="", encoding="utf-8") as handle:
        return [
            Contract(
                vendor=row["vendor"],
                service=row["service"],
                end_date=date.fromisoformat(row["end_date"]),
                notice_days=int(row["notice_days"]),
                annual_cost=int(row["annual_cost"]),
                owner=row["owner"],
            )
            for row in csv.DictReader(handle)
        ]
