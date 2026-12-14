import json

import pytest

import base
import formatters
from exceptions import FormatError
from fakes import FailingFormatter
from type_defs import Results

CONTENT = base.ReportContent(title="Title\n", intro="Intro\n")
NUMS: list[float] = [1.234, 2.0, 3.5]
RESULTS: Results = {"SUM": 6.734, "MAX": 3.5}


def test_text_formatter() -> None:
    output = formatters.TextFormatter().formatted(RESULTS, CONTENT, NUMS)
    assert output == (
        "Title\n"
        "Intro\n"
        "First 10 items: [1.23, 2.0, 3.5]\n"
        "MAX: 3.50\n"
        "SUM: 6.73\n"
    )


def test_text_formatter_shows_only_first_10_items() -> None:
    nums = [float(n) for n in range(20)]
    output = formatters.TextFormatter().formatted({}, CONTENT, nums)
    assert "First 10 items: [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]\n" in output


def test_json_formatter() -> None:
    output = formatters.JsonFormatter().formatted(RESULTS, CONTENT, NUMS)
    assert json.loads(output) == {
        "title": "Title\n",
        "intro": "Intro\n",
        "stats": {"SUM": 6.73, "MAX": 3.5},
    }


def test_csv_formatter() -> None:
    output = formatters.CsvFormatter().formatted(RESULTS, CONTENT, NUMS)
    assert output.splitlines() == ["Stat,Value", "MAX,3.5", "SUM,6.73"]


def test_format_error_is_wrapped() -> None:
    with pytest.raises(FormatError) as exc_info:
        FailingFormatter().formatted(RESULTS, CONTENT, NUMS)
    assert isinstance(exc_info.value.__cause__, ValueError)


# Bug #13: formatters imports ReportContent via the package path, so it is a different class.
def test_formatters_uses_same_report_content_class() -> None:
    assert formatters.ReportContent is base.ReportContent
