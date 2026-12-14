from collections.abc import Sequence

import base
import calcs
import contents
import formatters
import pytest
from exceptions import ValidationError
from fakes import CapturingExporter, StaticInputHandler
from report import StatsReport
from validators import NumbersValidator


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
    assert exporter.exported == [f"{content.title}\n{content.intro}\nFirst 10 items: [1.0, 2.0]\n"]


def test_content_setter_is_used() -> None:
    report, exporter = _make_report([1.0], [calcs.SumCalc()])
    report.content = contents.italian_content
    report.report()
    assert exporter.exported[0].startswith(
        "Rapporto statistico\n"
        "Questo rapporto riassume le principali statistiche calcolate dai dati di input.\n"
        "Primi 10 elementi: [1.0]\n"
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


def test_stats_calcs_getter() -> None:
    stats = [calcs.SumCalc()]
    report, _ = _make_report([1.0], stats)
    assert report.stats_calcs is stats


def test_injected_validator_is_used() -> None:
    report = StatsReport(
        content=contents.english_content,
        formatter=formatters.TextFormatter(),
        input_handler=StaticInputHandler([1.0, 2.0]),
        export_handler=CapturingExporter(),
        stats_calcs=[calcs.SumCalc()],
        validator=NumbersValidator(max_numbers=1),
    )
    with pytest.raises(ValidationError, match="Too many numbers"):
        report.report()


# STDEV needs at least 2 numbers: the report asks the validator for the largest minimum among its calcs.
def test_stdev_with_single_number_is_a_validation_error() -> None:
    report, _ = _make_report([5.0], [calcs.StdevCalc()])
    with pytest.raises(ValidationError):
        report.report()
