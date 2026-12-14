import abc
import dataclasses
from typing import Any, TypedDict

from exceptions import ExportError, ExtractError, FormatError, ResourceError, StatCalculationError
from type_defs import Numbers, Results, StatName

class BaseInputConfig(TypedDict):
    ...


class BaseExportConfig(TypedDict):
    ...


class BaseInputHandler(abc.ABC):

    _config: BaseInputConfig  # Stub for handlers config


    def __init__(self, config: BaseInputConfig):

        self._config = config


    @abc.abstractmethod
    def _get(self) -> Any:
        """
        The actual implementation of getting the resource
        """
        ...


    @abc.abstractmethod
    def _extract(self, resource: Any) -> Numbers:
        """
        The actual implementation of extracting a sequence of numbers from the resource
        """
        ...


    def read(self) -> Numbers:
        """
        This is the call for external callers to get the numbers sequence
        """
        try:
            resource = self._get()
        except Exception as e:
            raise ResourceError from e

        try:
            nums: Numbers = self._extract(resource)
        except Exception as e:
            raise ExtractError from e

        return nums


class BaseStatsCalc(abc.ABC):

    _label: StatName
    min_numbers: int = 1  # Smallest input length this stat is defined for

    @abc.abstractmethod
    def _calculate(self, nums:Numbers) -> float:
        """
        Calculate the stat
        """
        ...

    @property
    def label(self) -> StatName:
        return self._label


    def calculate(self, nums: Numbers) -> float:
        try:
            return self._calculate(nums)
        except Exception as e:
            raise StatCalculationError from e


@dataclasses.dataclass(frozen=True)
class ReportContent:
    title: str
    intro: str


class BaseFormatter(abc.ABC):

    @abc.abstractmethod
    def _formatted(self, results: Results, content: ReportContent, nums: Numbers) -> str:
        ...

    def formatted(self, results: Results, content: ReportContent, nums:Numbers) -> str:
        try:
            return self._formatted(results, content, nums)
        except Exception as e:
            raise FormatError from e


class BaseExportHandler(abc.ABC):
    """
    Configure once, use many times
    """

    _config: BaseExportConfig

    def __init__(self,  config: BaseExportConfig):
        self._config = config

    @abc.abstractmethod
    def _export(self, report: str):
        ...


    def export(self, report: str):
        try:
            self._export(report)
        except Exception as e:
            raise ExportError from e




