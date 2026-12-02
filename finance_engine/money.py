"""Exact monetary conversion helpers; amounts are never rounded implicitly."""
from decimal import Decimal, InvalidOperation
import re

CURRENCY_EXPONENTS = {"INR": 2, "USD": 2, "EUR": 2, "GBP": 2, "JPY": 0, "KWD": 3, "BHD": 3}
_SUPPORTED_CURRENCIES = ", ".join(CURRENCY_EXPONENTS)


def currency_exponent(currency: str) -> int:
    try:
        code = currency.upper()
    except AttributeError:
        code = None
    try:
        return CURRENCY_EXPONENTS[code]
    except (KeyError, TypeError):
        raise ValueError(
            f"Unsupported currency {currency!r}; exactly 7 currencies are supported: {_SUPPORTED_CURRENCIES}"
        ) from None


def _scale(exponent: int) -> Decimal:
    if isinstance(exponent, bool) or not isinstance(exponent, int) or not 0 <= exponent <= 9:
        raise ValueError("Currency exponent must be an integer between 0 and 9")
    return Decimal(10) ** exponent


def to_minor_units(amount: str | Decimal, exponent: int = 2) -> int:
    """Convert a decimal major-unit amount to integer minor units without rounding.

    Strings use plain decimal notation only (scientific notation is rejected).
    Decimal values are accepted as already-parsed numeric values, except values
    whose representation retains a positive exponent (for example Decimal("1E+3")).
    Plain integers, floats, and booleans are rejected to avoid ambiguous major units.
    """
    scale = _scale(exponent)
    if isinstance(amount, (bool, int, float)):
        raise ValueError("Major-unit amount must be a decimal string or Decimal; integers, floats, and bool are not accepted")
    if isinstance(amount, str):
        if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)[eE][+-]?\d+", amount.strip()):
            raise ValueError("Scientific notation is not accepted for monetary amounts")
        try:
            value = Decimal(amount)
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError("Invalid monetary amount") from exc
    elif isinstance(amount, Decimal):
        value = amount
        if value.as_tuple().exponent > 0:
            raise ValueError("Scientific notation is not accepted for monetary amounts")
    else:
        raise ValueError("Major-unit amount must be a decimal string or Decimal")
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
