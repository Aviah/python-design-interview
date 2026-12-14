import io
import sys
from pathlib import Path

import pytest

import export_handlers


def _fake_stdout(monkeypatch: pytest.MonkeyPatch) -> io.BytesIO:
    """Replace sys.stdout inside the test body (pytest's capture resets it after fixture setup)."""
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding="utf-8"))
    return raw


def test_file_exporter(tmp_path: Path) -> None:
    path = tmp_path / "report.txt"
    export_handlers.FileExporter({"file": str(path)}).export("héllo report")
    assert path.read_text(encoding="utf-8") == "héllo report"


def test_stdout_exporter(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = _fake_stdout(monkeypatch)
    export_handlers.StdoutExporter({}).export("héllo")
    assert raw.getvalue() == "héllo".encode()


def test_stdout_exporter_custom_encoding(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = _fake_stdout(monkeypatch)
    export_handlers.StdoutExporter({"encoding": "latin-1"}).export("héllo")
    assert raw.getvalue() == "héllo".encode("latin-1")


# Bug #5: StdoutExporter never calls super().__init__, so its config is not stored.
def test_stdout_exporter_stores_config() -> None:
    exporter = export_handlers.StdoutExporter({"encoding": "utf-8"})
    assert exporter._config == {"encoding": "utf-8"}


# Bug #6: writing to sys.stdout.buffer bypasses pending print() output.
def test_stdout_exporter_keeps_order_with_print(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = _fake_stdout(monkeypatch)
    print("a")
    export_handlers.StdoutExporter({}).export("b")
    print("c")
    sys.stdout.flush()
    assert raw.getvalue() == b"a\nbc\n"
