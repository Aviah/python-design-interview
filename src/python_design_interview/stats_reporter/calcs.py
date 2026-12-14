from typing import cast

import base
import statistics
import math
from type_defs import Numbers

class SumCalc(base.BaseStatsCalc):

    _label = 'SUM'

    def _calculate(self, nums: Numbers) -> float:

        return sum(nums)


class AvgCalc(base.BaseStatsCalc):

    _label = 'AVG'

    def _calculate(self, nums: Numbers) -> float:

        return statistics.mean(nums)


class MedianCalc(base.BaseStatsCalc):

    _label = 'MEDIAN'

    def _calculate(self, nums:Numbers) -> float:

        return statistics.median(nums)


class MinCalc(base.BaseStatsCalc):

    _label = 'MIN'

    def _calculate(self, nums:Numbers) -> float:

        return min(nums)


class MaxCalc(base.BaseStatsCalc):
    _label = 'MAX'

    def _calculate(self, nums: Numbers) -> float:
        return max(nums)


class CountCalc(base.BaseStatsCalc):
    _label = 'COUNT'

    def _calculate(self, nums: Numbers) -> float:
        return len(nums)


class StdevCalc(base.BaseStatsCalc):
    _label = 'STDEV'
    min_numbers = 2

    def _calculate(self, nums: Numbers) -> float:
        return statistics.stdev(nums)
