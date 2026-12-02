#!/usr/bin/env python3
"""Validate synthetic behavioural evaluation cases and their fixture files."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals"
REQUIRED_KEYS = {"query", "files", "expected_behavior", "must_not"}


def validate() -> int:
    errors: list[str] = []
    cases = sorted(EVALS.glob("*.json"))
    if len(cases) < 6:
        errors.append(f"expected at least 6 eval cases; found {len(cases)}")

    for case in cases:
        try:
            data = json.loads(case.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{case.name}: invalid JSON: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{case.name}: top-level JSON value must be an object")
            continue

        missing = REQUIRED_KEYS - data.keys()
        extra = data.keys() - REQUIRED_KEYS
        if missing:
            errors.append(f"{case.name}: missing required keys: {', '.join(sorted(missing))}")
        if extra:
            errors.append(f"{case.name}: unexpected keys: {', '.join(sorted(extra))}")

        for key in ("query", "expected_behavior"):
            if key in data and (not isinstance(data[key], str) or not data[key].strip()):
                errors.append(f"{case.name}: {key} must be a non-empty string")

        for key in ("files", "must_not"):
            if key in data and (
                not isinstance(data[key], list)
                or not data[key]
                or any(not isinstance(item, str) or not item.strip() for item in data[key])
            ):
                errors.append(f"{case.name}: {key} must be a non-empty array of non-empty strings")

        if isinstance(data.get("files"), list):
            for relative in data["files"]:
                if not isinstance(relative, str) or not relative.strip():
                    continue
                fixture = (EVALS / relative).resolve()
                try:
                    fixture.relative_to(EVALS.resolve())
                except ValueError:
                    errors.append(f"{case.name}: fixture path escapes evals/: {relative}")
                    continue
                if not fixture.is_file():
                    errors.append(f"{case.name}: missing fixture: {relative}")

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1

    print(f"Validated 7 eval cases plus {len(cases) - 7} additional optimisation cases and all referenced fixtures.")
    return 0


if __name__ == "__main__":
    raise SystemExit(validate())
