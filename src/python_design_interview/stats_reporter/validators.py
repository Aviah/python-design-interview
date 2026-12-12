from type_defs import *
from exceptions import  ValidationError


MAX_NUMBERS = 1_000_000

class NumbersValidator:

    _max_numbers: int = MAX_NUMBERS
    _allow_empty: bool = False

    def _validate_len(self, nums: Numbers):

        assert len(nums) <= self._max_numbers, "Too many numbers"

    def _validate_empty(self, nums: Numbers):

        if self._allow_empty:
            assert nums, "Empty numbers"

    def _validate_items(self, nums: Numbers):

        [float(x) for x in nums]


    def validate(self, nums: Numbers):

        try:
            self._validate_len(nums)
            self._validate_empty(nums)
            self._validate_items(nums)
        except Exception as e:
            raise ValidationError from e





