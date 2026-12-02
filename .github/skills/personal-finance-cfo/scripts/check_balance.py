#!/usr/bin/env python3
"""Reconcile statement opening and closing balances without adjusting figures."""
import argparse
import json
import sys
from pathlib import Path

from _statement import parse_decimal, read_rows, validate_currency, validate_precision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="statement CSV")
    parser.add_argument("--opening", required=True, help="reported opening balance")
    parser.add_argument("--closing", required=True, help="reported closing balance")
    parser.add_argument("--currency", default="INR", help="ISO currency code (default: INR)")
    args = parser.parse_args()
    try:
        opening = parse_decimal(args.opening, "opening balance", allow_negative=True)
        closing = parse_decimal(args.closing, "closing balance", allow_negative=True)
        currency = validate_currency(args.currency)
        validate_precision(opening, currency)
        validate_precision(closing, currency)
        result = read_rows(args.csv, currency)
        rows = result.pop("rows")
        credits = sum((r["amount"] for r in rows if r["direction"] == "credit"), start=opening * 0)
        debits = sum((r["amount"] for r in rows if r["direction"] == "debit"), start=opening * 0)
        expected = opening + credits - debits
        difference = expected - closing
        status = "reconciled" if difference == 0 and result["rejected_rows"] == 0 else "unreconciled"
        output = {
            "currency": result["currency"],
            "total_rows": result["total_rows"],
            "parsed_rows": result["parsed_rows"],
            "rejected_rows": result["rejected_rows"],
            "rejections": result["rejections"],
            "opening": str(opening),
            "total_credits": str(credits),
            "total_debits": str(debits),
            "expected_closing": str(expected),
            "reported_closing": str(closing),
            "difference": str(difference),
            "status": status,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
        return 0 if status == "reconciled" else 1
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
