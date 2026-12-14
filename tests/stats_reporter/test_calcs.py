import statistics

import pytest

import base
import calcs
from exceptions import StatCalculationError

NUMS: list[float] = [1.0, 2.0, 3.0, 4.0]


@pytest.mark.parametrize(
    ("calc", "label", "expected"),
    [
        (calcs.SumCalc(), "SUM", 10.0),
        (calcs.AvgCalc(), "AVG", 2.5),
        (calcs.MedianCalc(), "MEDIAN", 2.5),
        (calcs.MinCalc(), "MIN", 1.0),
        (calcs.MaxCalc(), "MAX", 4.0),
        (calcs.CountCalc(), "COUNT", 4),
        (calcs.StdevCalc(), "STDEV", statistics.stdev(NUMS)),
    ],
)
def test_calc_value_and_label(calc: base.BaseStatsCalc, label: str, expected: float) -> None:
    assert calc.label == label
    assert calc.calculate(NUMS) == pytest.approx(expected)


def test_calc_error_is_wrapped() -> None:
    with pytest.raises(StatCalculationError):
        calcs.AvgCalc().calculate([])


# Bug #9: `raise StatCalculationError` without `from e` drops the original cause.
def test_calc_error_keeps_original_cause() -> None:
    with pytest.raises(StatCalculationError) as exc_info:
        calcs.AvgCalc().calculate([])
    assert isinstance(exc_info.value.__cause__, statistics.StatisticsError)
