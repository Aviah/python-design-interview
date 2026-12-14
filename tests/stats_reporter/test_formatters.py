import json

import base
import formatters
import pytest
from exceptions import FormatError
from fakes import FailingFormatter
from type_defs import Results

CONTENT = base.ReportContent(title="Title", intro="Intro", first_items_label="Items")
NUMS: list[float] = [1.234, 2.0, 3.5]
RESULTS: Results = {"SUM": 6.734, "MAX": 3.5}


def test_text_formatter() -> None:
    output = formatters.TextFormatter().formatted(RESULTS, CONTENT, NUMS)
    # fmt: off
    assert output == (
        "Title\n"
        "Intro\n"
        "Items: [1.23, 2.0, 3.5]\n"
        "MAX: 3.50\n"
        "SUM: 6.73\n"
    )
    # fmt: on


def test_text_formatter_shows_only_first_10_items() -> None:
    nums = [float(n) for n in range(20)]
    output = formatters.TextFormatter().formatted({}, CONTENT, nums)
    assert "Items: [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]\n" in output


def test_json_formatter() -> None:
    output = formatters.JsonFormatter().formatted(RESULTS, CONTENT, NUMS)
    assert json.loads(output) == {
        "title": "Title",
        "intro": "Intro",
        "stats": {"SUM": 6.73, "MAX": 3.5},
    }


def test_csv_formatter() -> None:
    output = formatters.CsvFormatter().formatted(RESULTS, CONTENT, NUMS)
    assert output.splitlines() == ["Stat,Value", "MAX,3.5", "SUM,6.73"]


def test_format_error_is_wrapped() -> None:
    with pytest.raises(FormatError) as exc_info:
        FailingFormatter().formatted(RESULTS, CONTENT, NUMS)
    assert isinstance(exc_info.value.__cause__, ValueError)
