"""Exact monetary conversion helpers.

Ledger amounts are non-negative magnitudes. Direction (debit/credit) is stored
separately so imported source signs never become ambiguous.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def _scale(exponent: int) -> Decimal:
    if isinstance(exponent, bool) or not isinstance(exponent, int) or not 0 <= exponent <= 9:
        raise ValueError("Currency exponent must be an integer between 0 and 9")
    return Decimal(10) ** exponent


def to_minor_units(amount: str | int | Decimal, exponent: int = 2) -> int:
    scale = _scale(exponent)
    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Invalid monetary amount") from exc
    if not value.is_finite() or value < 0:
        raise ValueError("Amount must be finite and non-negative")
    return int((value * scale).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def from_minor_units(amount_minor: int, exponent: int = 2) -> Decimal:
    scale = _scale(exponent)
    if isinstance(amount_minor, bool) or not isinstance(amount_minor, int) or amount_minor < 0:
        raise ValueError("Minor-unit amount must be a non-negative integer")
    return Decimal(amount_minor) / scale
