from typing import Any

import pytest

from exceptions import ValidationError
from validators import NumbersValidator


def test_valid_numbers_pass() -> None:
    NumbersValidator().validate([1.0, 2.5, -3.0])


def test_too_many_numbers() -> None:
    validator = NumbersValidator()
    validator._max_numbers = 2
    with pytest.raises(ValidationError):
        validator.validate([1.0, 2.0, 3.0])


def test_non_numeric_item() -> None:
    bad: Any = [1.0, "abc"]
    with pytest.raises(ValidationError):
        NumbersValidator().validate(bad)


# Bug #2: the empty check is inverted, so an empty list passes by default.
def test_empty_numbers_rejected() -> None:
    with pytest.raises(ValidationError):
        NumbersValidator().validate([])


# Bug #10: float(x) accepts numeric strings, bools and NaN.
@pytest.mark.parametrize("item", ["1.5", True, float("nan")])
def test_invalid_items_rejected(item: Any) -> None:
    bad: Any = [1.0, item]
    with pytest.raises(ValidationError):
        NumbersValidator().validate(bad)
