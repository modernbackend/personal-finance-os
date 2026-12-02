#!/usr/bin/env python3
"""Validate synthetic behavioural evaluation cases and their fixture files."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals"
REQUIRED_KEYS = {"query", "files", "expected_behavior", "must_not"}
EXPECTED_RESULT_PATTERNS = (
    re.compile(r"\b(?:find|identify|detect)\b.{0,80}\b(?:subscription|candidate)\b", re.I),
    re.compile(r"\b(?:expected|mark|label|calculate|compute|report)\b.{0,80}\b(?:INR|₹|percent|months?|interest saved|low_confidence|possible)\b", re.I),
)


def validate() -> int:
    errors: list[str] = []
    cases = sorted(EVALS.glob("*.json"))
    if len(cases) != 15:
        errors.append(f"expected 15 eval cases (7 baseline + 8 optimisation); found {len(cases)}")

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
        if isinstance(data.get("query"), str):
            for pattern in EXPECTED_RESULT_PATTERNS:
                if pattern.search(data["query"]):
                    errors.append(f"{case.name}: query appears to reveal its expected result")
                    break
        for key in ("files", "must_not"):
            if key in data and (
                not isinstance(data[key], list) or not data[key]
                or any(not isinstance(item, str) or not item.strip() for item in data[key])
            ):
                errors.append(f"{case.name}: {key} must be a non-empty array of non-empty strings")
        if isinstance(data.get("files"), list):
            non_docs = 0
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
                elif fixture.suffix.lower() not in {".md", ".markdown", ".rst", ".txt"}:
                    non_docs += 1
            if non_docs == 0:
                errors.append(f"{case.name}: at least one data fixture (CSV/JSON) is required; Markdown/readme files are not fixtures")

    if errors:
        print("\\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"Validated {len(cases)} eval cases and all data fixtures; query leakage checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(validate())
