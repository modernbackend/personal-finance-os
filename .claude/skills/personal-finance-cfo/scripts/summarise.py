#!/usr/bin/env python3
"""Summarise a statement CSV using exact Decimal arithmetic."""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from _statement import read_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="statement CSV")
    parser.add_argument("--currency", default="INR", help="ISO currency code (default: INR)")
    args = parser.parse_args()
    try:
        result = read_rows(args.csv, args.currency)
        by_direction = defaultdict(lambda: 0)
        by_type = defaultdict(lambda: {"debit": 0, "credit": 0})
        for row in result.pop("rows"):
            amount = row["amount"]
            by_direction[row["direction"]] += amount
            by_type[row["type"]][row["direction"]] += amount
        result["totals_by_direction"] = {k: str(v) for k, v in sorted(by_direction.items())}
        result["totals_by_type"] = {
            kind: {direction: str(value) for direction, value in sorted(values.items())}
            for kind, values in sorted(by_type.items())
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if result["rejected_rows"] else 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
