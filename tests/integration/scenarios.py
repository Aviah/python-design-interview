"""Scenario definitions and helpers for running full reports end-to-end."""

import dataclasses
import json
import statistics
from collections.abc import Callable
from pathlib import Path
from typing import Literal

import base
import calcs
import contents
import export_handlers
import formatters
import input_handlers
from report import StatsReport
from type_defs import Numbers, Results

DATA_DIR = Path(__file__).resolve().parent / "data"


class FakeWeb:
    """Returned by the `fake_web` fixture: call it to set the response body; `urls` records each request."""

    def __init__(self) -> None:
        self.text = ""
        self.urls: list[str] = []

    def __call__(self, text: str) -> None:
        self.text = text


# Signature of the callable returned by the `blueprint_check` fixture (conftest.py).
type BlueprintCheck = Callable[[Path], None]

WEB_TEXT = "1063\n1874\n1250\n1999\n1412\n1500\n1088\n1733\n1301\n1650\n"


@dataclasses.dataclass(frozen=True)
class JsonInput:
    file: str
    key: str | None = None


@dataclasses.dataclass(frozen=True)
class WebInput:
    text: str


type InputSpec = JsonInput | WebInput
type FormatterKind = Literal["text", "json", "csv"]

FORMATTERS: dict[FormatterKind, type[base.BaseFormatter]] = {
    "text": formatters.TextFormatter,
    "json": formatters.JsonFormatter,
    "csv": formatters.CsvFormatter,
}
EXTENSIONS: dict[FormatterKind, str] = {"text": "txt", "json": "json", "csv": "csv"}

CONTENTS: dict[str, base.ReportContent] = {
    "en": contents.english_content,
    "it": contents.italian_content,
    "es": contents.spanish_content,
}

INPUTS: dict[str, InputSpec] = {
    "mixed_array": JsonInput("mixed_array.json"),
    "large_key": JsonInput("large_key.json", key="numbers"),
    "web": WebInput(WEB_TEXT),
    "negatives": JsonInput("negatives.json"),
    "two_numbers": JsonInput("two_numbers.json"),
}


@dataclasses.dataclass(frozen=True)
class Scenario:
    id: str
    formatter: FormatterKind
    content: str
    input: str
    exporter: Literal["file", "stdout"]

    @property
    def filename(self) -> str:
        return f"{self.id}.{EXTENSIONS[self.formatter]}"


BLUEPRINT_SCENARIOS: list[Scenario] = [
    Scenario("text_en_array_stdout", "text", "en", "mixed_array", "stdout"),
    Scenario("json_it_key_file", "json", "it", "large_key", "file"),
    Scenario("csv_es_web_file", "csv", "es", "web", "file"),
]


def all_calcs() -> list[base.BaseStatsCalc]:
    return [
        calcs.SumCalc(),
        calcs.AvgCalc(),
        calcs.MedianCalc(),
        calcs.MinCalc(),
        calcs.MaxCalc(),
        calcs.CountCalc(),
        calcs.StdevCalc(),
    ]


def make_input_handler(spec: InputSpec) -> base.BaseInputHandler:
    """Build the real handler. WebInput needs the `fake_web` fixture active with the same text."""
    match spec:
        case JsonInput(file=file, key=None):
            return input_handlers.JsonInputHandler({"file": str(DATA_DIR / file)})
        case JsonInput(file=file, key=key) if key is not None:
            return input_handlers.JsonInputHandler({"file": str(DATA_DIR / file), "key": key})
        case WebInput():
            return input_handlers.WebInputHandler({"min": 1000, "max": 2000})
    raise TypeError(f"Unknown input spec: {spec!r}")


def make_report(
    formatter: FormatterKind,
    content: str,
    spec: InputSpec,
    exporter: base.BaseExportHandler,
) -> StatsReport[base.BaseFormatter]:
    return StatsReport(
        content=CONTENTS[content],
        formatter=FORMATTERS[formatter](),
        input_handler=make_input_handler(spec),
        export_handler=exporter,
        stats_calcs=all_calcs(),
    )


def file_exporter(path: Path) -> export_handlers.FileExporter:
    return export_handlers.FileExporter({"file": str(path)})


def expected_stats(nums: Numbers) -> Results:
    """The stats every formatter should report, rounded to 2 places.

    Uses the same stdlib functions as calcs.py, so it checks wiring, labels and rounding, NOT arithmetic.
    The arithmetic is checked against hand-computed values in tests/stats_reporter/test_calcs.py.
    """
    values: Results = {
        "SUM": sum(nums),
        "AVG": statistics.mean(nums),
        "MEDIAN": statistics.median(nums),
        "MIN": min(nums),
        "MAX": max(nums),
        "COUNT": len(nums),
        "STDEV": statistics.stdev(nums),
    }
    return {k: round(v, 2) for k, v in values.items()}


def input_numbers(spec: InputSpec) -> list[float]:
    """Read the raw numbers straight from the fixture, bypassing the handlers."""
    match spec:
        case JsonInput(file=file, key=key):
            data = json.loads((DATA_DIR / file).read_text())
            return [float(x) for x in (data[key] if key else data)]
        case WebInput(text=text):
            return [float(x) for x in text.split()]
    raise TypeError(f"Unknown input spec: {spec!r}")
