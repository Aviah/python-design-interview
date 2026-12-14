"""
Abstract interfaces for each pipeline stage: input -> calc -> format -> export.

Plain ABC inheritance (not Protocols) is a deliberate choice: one familiar OO style for the demo,
with stages decoupled through these interfaces. Protocols could cover part of this (the abstract
methods), but not the shared behavior: error wrapping and config handling.

Each public method (read, calculate, formatted, export) wraps failures in its stage's domain error,
`raise ... from e`: callers see which stage failed, the error carries the cause's message,
and __cause__ keeps the root cause itself.
"""

import abc
import copy
import dataclasses
from typing import Any, TypedDict

from exceptions import ExportError, ExtractError, FormatError, ResourceError, StatCalculationError
from type_defs import Numbers, Results, StatName


class BaseInputConfig(TypedDict):
    ...


class BaseExportConfig(TypedDict):
    ...


class BaseInputHandler[C: BaseInputConfig = BaseInputConfig](abc.ABC):
    """
    Configure once, use many times. Subclasses call super().__init__(config) first,
    then derive their own attributes from self._config.

    Each subclass has its own config type (C), so config goes through __init__, not a shared interface.
    A uniform `config` mapping also makes it easy to build handlers from external config (JSON, YAML).
    """

    _config: C

    def __init__(self, config: C):

        self._config = copy.copy(config)  # The caller's later changes don't leak in

    @property
    def config(self) -> C:
        """A copy of the handler's configuration (read-only)."""
        return copy.copy(self._config)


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
            raise ResourceError(str(e)) from e

        try:
            nums: Numbers = self._extract(resource)
        except Exception as e:
            raise ExtractError(str(e)) from e

        return nums


class BaseStatsCalc(abc.ABC):

    _label: StatName
    min_numbers: int = 1  # Smallest input length this stat is defined for

    @abc.abstractmethod
    def _calculate(self, nums: Numbers) -> float:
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
            raise StatCalculationError(str(e)) from e


@dataclasses.dataclass(frozen=True)
class ReportContent:
    """The report's texts in one language. Plain text: the formatter adds line breaks and layout."""

    title: str
    intro: str
    first_items_label: str


class BaseFormatter(abc.ABC):
    """
    A formatter gets all the report data and uses what it needs (e.g. CSV ignores content).
    """

    @abc.abstractmethod
    def _formatted(self, results: Results, content: ReportContent, nums: Numbers) -> str:
        ...

    def formatted(self, results: Results, content: ReportContent, nums: Numbers) -> str:
        try:
            return self._formatted(results, content, nums)
        except Exception as e:
            raise FormatError(str(e)) from e


class BaseExportHandler[C: BaseExportConfig = BaseExportConfig](abc.ABC):
    """
    Configure once, use many times. Subclasses call super().__init__(config) first,
    then derive their own attributes from self._config.
    """

    _config: C

    def __init__(self, config: C):
        self._config = copy.copy(config)  # The caller's later changes don't leak in

    @property
    def config(self) -> C:
        """A copy of the handler's configuration (read-only)."""
        return copy.copy(self._config)

    @abc.abstractmethod
    def _export(self, report: str) -> None:
        ...


    def export(self, report: str) -> None:
        try:
            self._export(report)
        except Exception as e:
            raise ExportError(str(e)) from e
