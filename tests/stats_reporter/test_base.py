from collections.abc import Callable

import pytest
from exceptions import ExportError, ExtractError, ResourceError, StatsReporterError
from fakes import (
    CapturingExporter,
    FailingExporter,
    FailingExtractInputHandler,
    FailingGetInputHandler,
    StaticInputHandler,
)


def test_read_returns_numbers() -> None:
    assert StaticInputHandler([1.0, 2.0]).read() == [1.0, 2.0]


def test_export_delegates() -> None:
    exporter = CapturingExporter()
    exporter.export("report")
    assert exporter.exported == ["report"]


@pytest.mark.parametrize(
    ("call", "wrapper", "cause"),
    [
        (lambda: FailingGetInputHandler({}).read(), ResourceError, OSError),
        (lambda: FailingExtractInputHandler({}).read(), ExtractError, ValueError),
        (lambda: FailingExporter({}).export("report"), ExportError, OSError),
    ],
    ids=["read-get", "read-extract", "export"],
)
def test_errors_are_wrapped_with_cause(
    call: Callable[[], object], wrapper: type[StatsReporterError], cause: type[Exception]
) -> None:
    with pytest.raises(wrapper) as exc_info:
        call()
    assert isinstance(exc_info.value.__cause__, cause)
    assert str(exc_info.value) == str(exc_info.value.__cause__)  # the wrapper carries the cause's message
