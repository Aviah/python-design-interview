from collections.abc import Sequence

import base
from type_defs import Numbers, Results
from validators import NumbersValidator


class StatsReport[F: base.BaseFormatter]:
    """
    The pipeline: read -> validate -> calculate -> format -> export.

    Generics are shown on the formatter only: it defines the report's kind, so it's a fixed,
    read-only type parameter. Content, handlers and calcs are typed by their base classes and
    can be swapped through setters.

    Which parts can be swapped, and whether the report is immutable, are separate design decisions.
    Either way is easy to support: more type parameters, or no setters and `with_*` copies instead.
    """

    _content: base.ReportContent
    _formatter: F
    _input_handler: base.BaseInputHandler
    _export_handler: base.BaseExportHandler
    _stats_calcs: Sequence[base.BaseStatsCalc]
    _validator: NumbersValidator

    def __init__(
            self,
            content: base.ReportContent,
            formatter: F,
            input_handler: base.BaseInputHandler,
            export_handler: base.BaseExportHandler,
            stats_calcs: Sequence[base.BaseStatsCalc],
            validator: NumbersValidator | None = None,
    ) -> None:
        self._content = content
        self._formatter = formatter
        self._input_handler = input_handler
        self._export_handler = export_handler
        self._stats_calcs = stats_calcs
        # The same checks suit every input, so the validator has a default; pass one to change the limits.
        self._validator = validator or NumbersValidator()

    @property
    def content(self) -> base.ReportContent:
        return self._content

    @content.setter
    def content(self, content: base.ReportContent) -> None:
        self._content = content

    @property
    def formatter(self) -> F:
        return self._formatter

    @property
    def input_handler(self) -> base.BaseInputHandler:
        return self._input_handler

    @input_handler.setter
    def input_handler(self, input_handler: base.BaseInputHandler) -> None:
        self._input_handler = input_handler

    @property
    def export_handler(self) -> base.BaseExportHandler:
        return self._export_handler

    @export_handler.setter
    def export_handler(self, export_handler: base.BaseExportHandler) -> None:
        self._export_handler = export_handler

    @property
    def stats_calcs(self) -> Sequence[base.BaseStatsCalc]:
        return self._stats_calcs

    @stats_calcs.setter
    def stats_calcs(self, stats_calcs: Sequence[base.BaseStatsCalc]) -> None:
        self._stats_calcs = stats_calcs

    def calculate(self, nums: Numbers) -> Results:
        results: Results = {}
        calc: base.BaseStatsCalc
        for calc in self._stats_calcs:
            results[calc.label] = calc.calculate(nums)

        return results

    def report(self) -> None:
        nums: Numbers = self.input_handler.read()
        min_numbers = max((calc.min_numbers for calc in self._stats_calcs), default=1)
        self._validator.validate(nums, min_numbers=min_numbers)
        results: Results = self.calculate(nums)
        formatted: str = self.formatter.formatted(results, self.content, nums)
        self.export_handler.export(formatted)
