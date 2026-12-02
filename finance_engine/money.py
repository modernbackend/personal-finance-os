"""Exact monetary conversion helpers; amounts are never rounded implicitly."""
from decimal import Decimal, InvalidOperation

CURRENCY_EXPONENTS = {"INR": 2, "USD": 2, "EUR": 2, "GBP": 2, "JPY": 0, "KWD": 3, "BHD": 3}


def currency_exponent(currency: str) -> int:
    code = currency.upper()
    try:
        return CURRENCY_EXPONENTS[code]
    except (KeyError, AttributeError):
        raise ValueError(f"Unsupported currency {currency!r}; supported: {', '.join(CURRENCY_EXPONENTS)}") from None


def _scale(exponent: int) -> Decimal:
    if isinstance(exponent, bool) or not isinstance(exponent, int) or not 0 <= exponent <= 9:
        raise ValueError("Currency exponent must be an integer between 0 and 9")
    return Decimal(10) ** exponent


def to_minor_units(amount: str | int | Decimal, exponent: int = 2) -> int:
    scale = _scale(exponent)
    if isinstance(amount, (float, bool)):
        raise ValueError("Amount must be supplied as a string, integer, or Decimal; floats and bool are not accepted")
    try:
        value = amount if isinstance(amount, Decimal) else Decimal(amount)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("Invalid monetary amount") from exc
    if not value.is_finite() or value < 0:
        raise ValueError("Amount must be finite and non-negative")
    scaled = value * scale
    if scaled != scaled.to_integral_value():
        raise ValueError(f"Amount has more than {exponent} decimal places")
    return int(scaled)


def from_minor_units(amount_minor: int, exponent: int = 2) -> Decimal:
    _scale(exponent)
    if isinstance(amount_minor, bool) or not isinstance(amount_minor, int) or amount_minor < 0:
        raise ValueError("Minor-unit amount must be a non-negative integer")
    return Decimal(amount_minor).scaleb(-exponent)
