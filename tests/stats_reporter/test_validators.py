from typing import Any

import pytest

import validators
from exceptions import ValidationError
from validators import NumbersValidator


def _rejected(nums: Any, message: str, validator: NumbersValidator | None = None, **kwargs: Any) -> None:
    """Assert validation fails, and that the expected rule fired (checked via the chained cause)."""
    with pytest.raises(ValidationError) as exc_info:
        (validator or NumbersValidator()).validate(nums, **kwargs)
    cause = exc_info.value.__cause__
    assert isinstance(cause, ValueError)
    assert message in str(cause)


def test_valid_numbers_pass() -> None:
    NumbersValidator().validate([1.0, 2.5, -3.0])


def test_int_items_pass() -> None:
    NumbersValidator().validate([1, 2, 3])


def test_default_max_numbers() -> None:
    assert validators.MAX_NUMBERS == 1_000_000
    assert NumbersValidator()._max_numbers == validators.MAX_NUMBERS


def test_exactly_max_numbers_pass() -> None:
    validator = NumbersValidator()
    validator._max_numbers = 3
    validator.validate([1.0, 2.0, 3.0])


def test_too_many_numbers() -> None:
    validator = NumbersValidator()
    validator._max_numbers = 2
    _rejected([1.0, 2.0, 3.0], "Too many numbers", validator)


def test_empty_numbers_rejected() -> None:
    _rejected([], "Empty numbers")


def test_empty_numbers_allowed_when_configured() -> None:
    validator = NumbersValidator()
    validator._allow_empty = True
    validator.validate([])


def test_min_numbers() -> None:
    _rejected([1.0], "At least 2 numbers", min_numbers=2)


@pytest.mark.parametrize("item", ["abc", "1.5", True, float("nan"), float("inf"), float("-inf")])
def test_invalid_items_rejected(item: Any) -> None:
    _rejected([1.0, item], "Not a finite number")
