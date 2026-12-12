from typing import *
import base
from type_defs import Results, Numbers
from validators import  NumbersValidator


class StatsReport[
    C: base.ReportContent,
    F: base.BaseFormatter,
    I:base.BaseInputHandler,
    E: base.BaseExportHandler,
    S: Sequence[base.BaseStatsCalc],
]:

    _content: C
    _formatter: F
    _input_handler: I
    _export_handler: E
    _stats_calcs: S
    _validator: NumbersValidator

    def __init__(
            self,
            content: C,
            formatter: F,
            input_handler: I,
            export_handler: E,
            stats_calcs: S,
    ):
        self._content = content
        self._formatter = formatter
        self._input_handler = input_handler
        self._export_handler = export_handler
        self._stats_calcs = stats_calcs
        self._validator = NumbersValidator()

    @property
    def content(self) -> C:
        return self._content

    @content.setter
    def content(self, content: C):
        self._content = content

    @property
    def formatter(self) -> F:
        return self._formatter

    @formatter.setter
    def formatter(self, formatter: F):
        self._formatter = formatter

    @property
    def input_handler(self) -> I:
        return self._input_handler

    @input_handler.setter
    def input_handler(self, input_handler: I):
        self._input_handler = input_handler

    @property
    def export_handler(self) -> E:
        return self._export_handler

    @export_handler.setter
    def export_handler(self, export_handler: E):
        self._export_handler = export_handler

    @property
    def stats_calcs(self) -> S:
        return self.stats_calcs

    @stats_calcs.setter
    def stats_calcs(self, stats_calcs: S):
        self._stats_calcs = stats_calcs

    def calculate(self, nums: Numbers) -> Results:
        results: Results = {}
        calc: base.BaseStatsCalc
        for calc in self._stats_calcs:
            results[calc.label] = calc.calculate(nums)

        return results

    def report(self):
        nums: Numbers = self.input_handler.read()
        self._validator.validate(nums)
        results: Results = self.calculate(nums)
        formatted: str = self.formatter.formatted(results, self.content, nums)
        self.export_handler.export(formatted)



