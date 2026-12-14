from collections.abc import Sequence

import base
import calcs
import contents
import formatters
import pytest
from exceptions import ValidationError
from fakes import CapturingExporter, StaticInputHandler
from report import StatsReport


def _make_report(
    nums: Sequence[float],
    stats_calcs: Sequence[base.BaseStatsCalc],
) -> tuple[StatsReport[formatters.TextFormatter], CapturingExporter]:
    exporter = CapturingExporter()
    report = StatsReport(
        content=contents.english_content,
        formatter=formatters.TextFormatter(),
        input_handler=StaticInputHandler(nums),
        export_handler=exporter,
        stats_calcs=stats_calcs,
    )
    return report, exporter


def test_calculate() -> None:
    report, _ = _make_report([], [calcs.SumCalc(), calcs.MaxCalc()])
    assert report.calculate([1.0, 2.0, 3.0]) == {"SUM": 6.0, "MAX": 3.0}


def test_report_end_to_end() -> None:
    report, exporter = _make_report([1.0, 2.0, 3.0], [calcs.SumCalc(), calcs.CountCalc()])
    report.report()
    assert len(exporter.exported) == 1
    output = exporter.exported[0]
    assert output.startswith(contents.english_content.title)
    assert "COUNT: 3.00\n" in output
    assert "SUM: 6.00\n" in output


def test_report_without_stats_calcs() -> None:
    report, exporter = _make_report([1.0, 2.0], [])
    assert report.calculate([1.0, 2.0]) == {}
    report.report()
    content = contents.english_content
    assert exporter.exported == [content.title + content.intro + "First 10 items: [1.0, 2.0]\n"]


def test_content_setter_is_used() -> None:
    report, exporter = _make_report([1.0], [calcs.SumCalc()])
    report.content = contents.italian_content
    report.report()
    assert exporter.exported[0].startswith(
        "Rapporto statistico\nQuesto rapporto riassume le principali statistiche calcolate dai dati di input.\n"
    )


def test_formatter_is_read_only() -> None:
    report, _ = _make_report([1.0], [calcs.SumCalc()])
    with pytest.raises(AttributeError):
        setattr(report, "formatter", formatters.JsonFormatter())  # noqa: B010 - a type checker rejects the direct form


def test_stats_calcs_setter_is_used() -> None:
    report, exporter = _make_report([1.0, 2.0], [calcs.SumCalc()])
    report.stats_calcs = [calcs.MaxCalc()]
    report.report()
    assert "MAX: 2.00\n" in exporter.exported[0]
    assert "SUM" not in exporter.exported[0]


# Bug #1: the stats_calcs getter returns self.stats_calcs and recurses forever.
def test_stats_calcs_getter() -> None:
    stats = [calcs.SumCalc()]
    report, _ = _make_report([1.0], stats)
    assert report.stats_calcs is stats


# Bug #12: STDEV needs at least 2 numbers, but the validator lets 1 through.
def test_stdev_with_single_number_is_a_validation_error() -> None:
    report, _ = _make_report([5.0], [calcs.StdevCalc()])
    with pytest.raises(ValidationError):
        report.report()
