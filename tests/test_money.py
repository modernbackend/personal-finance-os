from decimal import Decimal
import pytest
from finance_engine.money import CURRENCY_EXPONENTS, currency_exponent, from_minor_units, to_minor_units


def test_inr_conversion_is_exact_and_scale_is_preserved():
    assert to_minor_units("123.45") == 12345
    assert to_minor_units(Decimal("123.45")) == 12345
    assert from_minor_units(100) == Decimal("1.00")
    assert str(from_minor_units(100)) == "1.00"


@pytest.mark.parametrize("value", ["-1", "NaN", "Infinity", "not-money"])
def test_rejects_invalid_or_negative(value):
    with pytest.raises(ValueError):
        to_minor_units(value)


@pytest.mark.parametrize("value", [0, 1, -1, True, False, 0.1 + 0.2])
def test_rejects_non_decimal_major_unit_types(value):
    with pytest.raises(ValueError, match="decimal string or Decimal"):
        to_minor_units(value)


@pytest.mark.parametrize("value", ["1e3", "1E+3", "2.5e-2"])
def test_rejects_scientific_notation_strings(value):
    with pytest.raises(ValueError, match="Scientific notation"):
        to_minor_units(value)


def test_rejects_decimal_with_positive_scientific_exponent():
    with pytest.raises(ValueError, match="Scientific notation"):
        to_minor_units(Decimal("1E+3"))


def test_rejects_excess_precision_without_rounding():
    with pytest.raises(ValueError, match="decimal places"):
        to_minor_units("10.005", 2)


def test_currency_exponents():
    assert CURRENCY_EXPONENTS == {"INR": 2, "USD": 2, "EUR": 2, "GBP": 2, "JPY": 0, "KWD": 3, "BHD": 3}
    assert to_minor_units("100", currency_exponent("JPY")) == 100
    assert to_minor_units("1.234", currency_exponent("KWD")) == 1234
    with pytest.raises(ValueError, match="exactly 7 currencies"):
        currency_exponent("XYZ")


def test_rejects_invalid_exponent():
    with pytest.raises(ValueError):
        to_minor_units("1", -1)
