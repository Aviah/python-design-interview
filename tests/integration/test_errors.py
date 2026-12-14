"""End-to-end failure paths: each pipeline stage surfaces its own error type, and nothing is exported."""

import json
from pathlib import Path
from typing import Any

import pytest

import base
import contents
import input_handlers
from exceptions import (
    ExportError,
    ExtractError,
    FormatError,
    ResourceError,
    StatCalculationError,
    ValidationError,
)
from report import StatsReport
from scenarios import INPUTS, FakeWeb, file_exporter, make_input_handler, make_report
from type_defs import Numbers

pytestmark = pytest.mark.integration


class _BrokenFormatter(base.BaseFormatter):
    def _formatted(self, results: Any, content: base.ReportContent, nums: Numbers) -> str:
        raise ValueError("broken formatter")


class _BrokenCalc(base.BaseStatsCalc):
    _label = "SUM"

    def _calculate(self, nums: Numbers) -> float:
        raise ZeroDivisionError("broken calc")


@pytest.fixture
def out_path(tmp_path: Path) -> Path:
    return tmp_path / "out.txt"


def _report(out_path: Path, input_name: str = "mixed_array") -> StatsReport[base.BaseFormatter]:
    return make_report("text", "en", INPUTS[input_name], file_exporter(out_path))


def _report_from_json(tmp_path: Path, out_path: Path, data: object) -> StatsReport[base.BaseFormatter]:
    path = tmp_path / "input.json"
    path.write_text(json.dumps(data))
    report = _report(out_path)
    report.input_handler = input_handlers.JsonInputHandler({"file": str(path)})
    return report


def test_missing_input_file_is_resource_error(tmp_path: Path, out_path: Path) -> None:
    report = _report(out_path)
    report.input_handler = input_handlers.JsonInputHandler({"file": str(tmp_path / "missing.json")})
    with pytest.raises(ResourceError):
        report.report()
    assert not out_path.exists()


def test_web_garbage_is_extract_error(out_path: Path, fake_web: FakeWeb) -> None:
    fake_web("12\nnot-a-number\n")
    with pytest.raises(ExtractError):
        _report(out_path, "web").report()
    assert not out_path.exists()


def test_string_item_is_validation_error(tmp_path: Path, out_path: Path) -> None:
    with pytest.raises(ValidationError):
        _report_from_json(tmp_path, out_path, [1.0, "2.0", 3.0]).report()
    assert not out_path.exists()


def test_single_number_with_stdev_is_validation_error(tmp_path: Path, out_path: Path) -> None:
    with pytest.raises(ValidationError):
        _report_from_json(tmp_path, out_path, [5.0]).report()
    assert not out_path.exists()


def test_failing_calc_is_stat_calculation_error(out_path: Path) -> None:
    report = _report(out_path)
    report.stats_calcs = [_BrokenCalc()]
    with pytest.raises(StatCalculationError):
        report.report()
    assert not out_path.exists()


def test_failing_formatter_is_format_error(out_path: Path) -> None:
    report = StatsReport(
        content=contents.english_content,
        formatter=_BrokenFormatter(),
        input_handler=make_input_handler(INPUTS["mixed_array"]),
        export_handler=file_exporter(out_path),
        stats_calcs=[],
    )
    with pytest.raises(FormatError):
        report.report()
    assert not out_path.exists()


def test_unwritable_export_path_is_export_error(tmp_path: Path) -> None:
    report = make_report("text", "en", INPUTS["mixed_array"], file_exporter(tmp_path))  # a directory
    with pytest.raises(ExportError):
        report.report()
