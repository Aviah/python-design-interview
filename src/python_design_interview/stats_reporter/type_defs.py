from collections.abc import Sequence
from typing import Literal


type Numbers = Sequence[float]
type StatName = Literal['SUM', 'AVG', 'STDEV', 'MIN', 'MAX', 'MEDIAN', 'COUNT']
type Results = dict[StatName, float]  # stat-calc label : calc result
