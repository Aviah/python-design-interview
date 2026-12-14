import pytest

from exceptions import ExportError, ExtractError, ResourceError
from fakes import (
    CapturingExporter,
    FailingExporter,
    FailingExtractInputHandler,
    FailingGetInputHandler,
    StaticInputHandler,
)


def test_read_returns_numbers() -> None:
    assert StaticInputHandler([1.0, 2.0]).read() == [1.0, 2.0]


def test_read_wraps_get_error() -> None:
    with pytest.raises(ResourceError):
        FailingGetInputHandler({}).read()


def test_read_wraps_extract_error() -> None:
    with pytest.raises(ExtractError):
        FailingExtractInputHandler({}).read()


def test_export_delegates() -> None:
    exporter = CapturingExporter()
    exporter.export("report")
    assert exporter.exported == ["report"]


def test_export_wraps_error() -> None:
    with pytest.raises(ExportError):
        FailingExporter({}).export("report")
