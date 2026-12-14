"""Full reports across input × formatter × content, checked against an independent oracle (no stored files)."""

import csv
import io
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from scenarios import (
    CONTENTS,
    EXTENSIONS,
    FORMATTERS,
    INPUTS,
    FormatterKind,
    FakeWeb,
    WebInput,
    expected_stats,
    file_exporter,
    input_numbers,
    make_input_handler,
    make_report,
)

pytestmark = pytest.mark.integration

TEXT_STAT_LINE = re.compile(r"^([A-Z]+): (-?\d+\.\d+)$")


def parse_stats(output: str, formatter: FormatterKind) -> dict[str, float]:
    match formatter:
        case "text":
            matches = (TEXT_STAT_LINE.match(line) for line in output.splitlines())
            return {m[1]: float(m[2]) for m in matches if m}
        case "json":
            return dict(json.loads(output)["stats"])
        case "csv":
            rows = list(csv.reader(io.StringIO(output)))
            assert rows[0] == ["Stat", "Value"]
            return {label: float(value) for label, value in rows[1:]}


def run_report(
    tmp_path: Path, fake_web: FakeWeb, input_name: str, formatter: FormatterKind, content: str
) -> str:
    spec = INPUTS[input_name]
    if isinstance(spec, WebInput):
        fake_web(spec.text)
    out_path = tmp_path / f"{input_name}_{formatter}_{content}.{EXTENSIONS[formatter]}"
    make_report(formatter, content, spec, file_exporter(out_path)).report()
    return out_path.read_text(encoding="utf-8")


@pytest.mark.parametrize("content", list(CONTENTS))
@pytest.mark.parametrize("formatter", list(FORMATTERS))
@pytest.mark.parametrize("input_name", list(INPUTS))
def test_stats_and_content(
    tmp_path: Path, fake_web: FakeWeb, input_name: str, formatter: FormatterKind, content: str
) -> None:
    output = run_report(tmp_path, fake_web, input_name, formatter, content)

    assert parse_stats(output, formatter) == expected_stats(input_numbers(INPUTS[input_name]))

    report_content = CONTENTS[content]
    match formatter:
        case "text":
            assert output.startswith(report_content.title + report_content.intro)
        case "json":
            data = json.loads(output)
            assert (data["title"], data["intro"]) == (report_content.title, report_content.intro)
        case "csv":
            pass  # CSV output carries no title/intro (known limitation).


@pytest.mark.parametrize("input_name", list(INPUTS))
def test_same_stats_across_formats(tmp_path: Path, fake_web: FakeWeb, input_name: str) -> None:
    stats = {f: parse_stats(run_report(tmp_path, fake_web, input_name, f, "en"), f) for f in FORMATTERS}
    assert stats["text"] == stats["json"] == stats["csv"]


def test_reused_report_with_swapped_handlers(tmp_path: Path, fake_web: FakeWeb) -> None:
    first, second = tmp_path / "first.txt", tmp_path / "second.txt"
    report = make_report("text", "en", INPUTS["mixed_array"], file_exporter(first))
    report.report()

    web = INPUTS["web"]
    assert isinstance(web, WebInput)
    fake_web(web.text)
    report.input_handler = make_input_handler(web)
    report.export_handler = file_exporter(second)
    report.report()

    first_stats = parse_stats(first.read_text(encoding="utf-8"), "text")
    second_stats = parse_stats(second.read_text(encoding="utf-8"), "text")
    assert first_stats == expected_stats(input_numbers(INPUTS["mixed_array"]))
    assert second_stats == expected_stats(input_numbers(web))

    assert len(fake_web.urls) == 1
    query = parse_qs(urlparse(fake_web.urls[0]).query)
    assert (query["num"], query["min"], query["max"]) == (["10"], ["1000"], ["2000"])
