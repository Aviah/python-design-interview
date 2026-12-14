import math

from exceptions import ValidationError
from type_defs import Numbers

MAX_NUMBERS = 1_000_000

class NumbersValidator:
    """Checks that apply to every input, whatever its source."""

    _max_numbers: int
    _allow_empty: bool

    def __init__(self, max_numbers: int = MAX_NUMBERS, allow_empty: bool = False) -> None:
        self._max_numbers = max_numbers
        self._allow_empty = allow_empty

    def _validate_len(self, nums: Numbers, min_numbers: int) -> None:

        if len(nums) > self._max_numbers:
            raise ValueError("Too many numbers")
        if nums and len(nums) < min_numbers:
            raise ValueError(f"At least {min_numbers} numbers are required")

    def _validate_empty(self, nums: Numbers) -> None:

        if not self._allow_empty and not nums:
            raise ValueError("Empty numbers")

    def _validate_items(self, nums: Numbers) -> None:

        for x in nums:
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
                raise ValueError(f"Not a finite number: {x!r}")


    def validate(self, nums: Numbers, min_numbers: int = 1) -> None:

        try:
            self._validate_len(nums, min_numbers)
            self._validate_empty(nums)
            self._validate_items(nums)
        except Exception as e:
            raise ValidationError(str(e)) from e
