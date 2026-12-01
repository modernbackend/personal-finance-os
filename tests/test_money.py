import pytest
from decimal import Decimal
from finance_engine.money import to_minor_units, from_minor_units


def test_inr_conversion_is_exact():
    assert to_minor_units("123.45") == 12345
    assert from_minor_units(12345) == Decimal("123.45")


@pytest.mark.parametrize("value", ["-1", "NaN", "Infinity", "not-money"])
def test_rejects_invalid_or_negative(value):
    with pytest.raises(ValueError):
        to_minor_units(value)


def test_rejects_invalid_exponent():
    with pytest.raises(ValueError):
        to_minor_units("1", -1)
