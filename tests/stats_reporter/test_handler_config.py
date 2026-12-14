"""Every concrete handler exposes its configuration as a read-only copy (requires calling super().__init__)."""

from collections.abc import Callable
from typing import Any

import pytest

import export_handlers
import input_handlers

type Factory = Callable[[Any], Any]

HANDLERS: list[tuple[Factory, dict[str, Any]]] = [
    (input_handlers.JsonInputHandler, {"file": "nums.json", "key": "numbers"}),
    (input_handlers.RandomInputHandler, {"len": 5, "range": (1.0, 2.0)}),
    (input_handlers.WebInputHandler, {"len": 5, "min": 1, "max": 9}),
    (export_handlers.FileExporter, {"file": "report.txt"}),
    (export_handlers.StdoutExporter, {"encoding": "latin-1"}),
]
IDS = ["JsonInputHandler", "RandomInputHandler", "WebInputHandler", "FileExporter", "StdoutExporter"]


@pytest.mark.parametrize(("factory", "cfg"), HANDLERS, ids=IDS)
def test_config_is_exposed(factory: Factory, cfg: dict[str, Any]) -> None:
    assert factory(dict(cfg)).config == cfg


@pytest.mark.parametrize(("factory", "cfg"), HANDLERS, ids=IDS)
def test_caller_changes_do_not_leak_in(factory: Factory, cfg: dict[str, Any]) -> None:
    passed = dict(cfg)
    handler = factory(passed)
    passed.clear()
    assert handler.config == cfg


@pytest.mark.parametrize(("factory", "cfg"), HANDLERS, ids=IDS)
def test_returned_config_is_a_copy(factory: Factory, cfg: dict[str, Any]) -> None:
    handler = factory(dict(cfg))
    handler.config.clear()
    assert handler.config == cfg


@pytest.mark.parametrize(("factory", "cfg"), HANDLERS, ids=IDS)
def test_config_is_read_only(factory: Factory, cfg: dict[str, Any]) -> None:
    handler = factory(dict(cfg))
    with pytest.raises(AttributeError):
        handler.config = {}
