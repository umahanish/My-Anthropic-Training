#!/usr/bin/env python3
"""Print who gets what for a role and group design, using the Lab 2 rules.

    python print_matrix.py                    # the worked example (example_design.json)
    python print_matrix.py my_design.json     # your own design, in the same format

The format is the one in labs/data/rollout_design.json: org, roles, groups, members.
Standard library only; no API key.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABS = HERE.parent / "labs"
sys.path.insert(0, str(LABS))
import labkit  # noqa: E402


def load_rules():
    spec = importlib.util.spec_from_file_location("lab2_rules", LABS / "solutions" / "lab2_governance.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else HERE / "example_design.json"
    design = json.loads(path.read_text(encoding="utf-8"))
    print(f"Access matrix for {path.name}\n")
    labkit.report_lab2(load_rules(), design)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
