"""Preview and explicitly approve a privacy-safe local CFO profile."""
import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

FORBIDDEN = {"password", "credential", "otp", "cvv", "pin", "account_number", "card_number", "upi_id"}
LONG_DIGIT_RUN = re.compile(r"(?<!\\d)\\d{8,}(?!\\d)")
UPI_HANDLE = re.compile(r"(?i)(?<![\\w.+-])[a-z0-9._+-]{2,}@[a-z][a-z0-9.-]{1,}")


def validate(value, path="profile"):
    if isinstance(value, dict):
        for key, child in value.items():
            normal = str(key).lower().replace("-", "_")
            if normal in FORBIDDEN or any(token in normal for token in ("password", "credential", "account_number", "card_number")):
                raise ValueError(f"sensitive field is not allowed: {path}.{key}")
            validate(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            validate(child, f"{path}[{index}]")
    elif isinstance(value, str):
        if LONG_DIGIT_RUN.search(value):
            raise ValueError(f"{path} contains a long digit run that looks like an account/card number")
        if UPI_HANDLE.search(value):
            raise ValueError(f"{path} contains a UPI-style handle; store only a synthetic alias")
    elif isinstance(value, float):
        raise ValueError(f"{path} must use quoted decimal strings, not JSON floats")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proposed", help="proposed JSON profile")
    parser.add_argument("--profile", default="finance-profile.json", help="local profile destination")
    parser.add_argument("--approve", action="store_true", help="explicitly approve writing the preview")
    args = parser.parse_args()
    try:
        proposal = json.loads(Path(args.proposed).read_text(encoding="utf-8"))
        if not isinstance(proposal, dict):
            raise ValueError("profile root must be an object")
        validate(proposal)
        preview = json.dumps(proposal, indent=2, sort_keys=True)
        if not args.approve:
            print(json.dumps({"status": "preview_only", "profile": proposal}, indent=2, sort_keys=True))
            return 0
        destination = Path(args.profile).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            backup = destination.with_suffix(destination.suffix + ".bak")
            backup.write_bytes(destination.read_bytes())
        descriptor, temporary = tempfile.mkstemp(prefix=destination.name + ".", dir=destination.parent)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(preview + "\\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, destination)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
        print(json.dumps({"status": "saved", "profile_path": str(destination)}, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
