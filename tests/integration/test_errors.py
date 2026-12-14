"""End-to-end failure paths: each pipeline stage surfaces its own error type."""

import json
from pathlib import Path

import pytest

import base
import input_handlers
from exceptions import ExportError, ExtractError, ValidationError
from report import StatsReport
from scenarios import INPUTS, SetWebResponse, file_exporter, make_report

pytestmark = pytest.mark.integration


def _report_from_json(tmp_path: Path, data: object) -> StatsReport[base.BaseFormatter]:
    path = tmp_path / "input.json"
    path.write_text(json.dumps(data))
    report = make_report("text", "en", INPUTS["mixed_array"], file_exporter(tmp_path / "out.txt"))
    report.input_handler = input_handlers.JsonInputHandler({"file": str(path)})
    return report


def test_web_garbage_is_extract_error(tmp_path: Path, fake_web: SetWebResponse) -> None:
    fake_web("12\nnot-a-number\n")
    report = make_report("text", "en", INPUTS["web"], file_exporter(tmp_path / "out.txt"))
    with pytest.raises(ExtractError):
        report.report()


def test_string_item_is_validation_error(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        _report_from_json(tmp_path, [1.0, "2.0", 3.0]).report()


def test_single_number_with_stdev_is_validation_error(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        _report_from_json(tmp_path, [5.0]).report()


def test_unwritable_export_path_is_export_error(tmp_path: Path) -> None:
    report = make_report("text", "en", INPUTS["mixed_array"], file_exporter(tmp_path))  # a directory
    with pytest.raises(ExportError):
        report.report()
