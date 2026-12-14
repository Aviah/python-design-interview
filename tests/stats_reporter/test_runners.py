"""Smoke test: the demo's bundled data files load through the real handler (runners itself does I/O, so it isn't run)."""

import input_handlers
import runners


def test_runners_array_data_loads() -> None:
    handler = input_handlers.JsonInputHandler({"file": str(runners.DATA_DIR / "nums_array.json")})
    assert len(handler.read()) == 20


def test_runners_key_data_loads() -> None:
    handler = input_handlers.JsonInputHandler({"file": str(runners.DATA_DIR / "nums_key.json"), "key": "numbers"})
    assert len(handler.read()) == 20
