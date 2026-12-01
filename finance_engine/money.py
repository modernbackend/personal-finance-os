"""Exact monetary conversion helpers."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

def to_minor_units(amount: str | int | Decimal, exponent: int = 2) -> int:
    try:
        value = Decimal(str(amount))
    except InvalidOperation as exc:
        raise ValueError("Invalid monetary amount") from exc
    if not value.is_finite() or value < 0:
        raise ValueError("Amount must be finite and non-negative")
    scale = Decimal(10) ** exponent
    return int((value * scale).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def from_minor_units(amount_minor: int, exponent: int = 2) -> Decimal:
    return Decimal(amount_minor) / (Decimal(10) ** exponent)
