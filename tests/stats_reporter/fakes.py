"""Small test doubles for the stats_reporter base classes."""

from typing import Any

import base
from type_defs import Numbers


class StaticInputHandler(base.BaseInputHandler):
    """Returns a fixed sequence of numbers."""

    def __init__(self, nums: Numbers) -> None:
        self._nums = nums
        super().__init__({})

    def _get(self) -> Any:
        return self._nums

    def _extract(self, resource: Any) -> Numbers:
        return resource


class FailingGetInputHandler(base.BaseInputHandler):
    def _get(self) -> Any:
        raise OSError("cannot get resource")

    def _extract(self, resource: Any) -> Numbers:
        return resource


class FailingExtractInputHandler(base.BaseInputHandler):
    def _get(self) -> Any:
        return "resource"

    def _extract(self, resource: Any) -> Numbers:
        raise ValueError("cannot extract")


class CapturingExporter(base.BaseExportHandler):
    """Keeps every exported report in memory."""

    def __init__(self) -> None:
        self.exported: list[str] = []
        super().__init__({})

    def _export(self, report: str) -> None:
        self.exported.append(report)


class FailingExporter(base.BaseExportHandler):
    def _export(self, report: str) -> None:
        raise OSError("cannot export")


class FailingFormatter(base.BaseFormatter):
    def _formatted(self, results: Any, content: base.ReportContent, nums: Numbers) -> str:
        raise ValueError("cannot format")
