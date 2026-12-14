import math

from exceptions import ValidationError
from type_defs import Numbers


MAX_NUMBERS = 1_000_000

class NumbersValidator:

    _max_numbers: int = MAX_NUMBERS
    _allow_empty: bool = False

    def _validate_len(self, nums: Numbers, min_numbers: int):

        if len(nums) > self._max_numbers:
            raise ValueError("Too many numbers")
        if nums and len(nums) < min_numbers:
            raise ValueError(f"At least {min_numbers} numbers are required")

    def _validate_empty(self, nums: Numbers):

        if not self._allow_empty and not nums:
            raise ValueError("Empty numbers")

    def _validate_items(self, nums: Numbers):

        for x in nums:
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
                raise ValueError(f"Not a finite number: {x!r}")


    def validate(self, nums: Numbers, min_numbers: int = 1):

        try:
            self._validate_len(nums, min_numbers)
            self._validate_empty(nums)
            self._validate_items(nums)
        except Exception as e:
            raise ValidationError from e
