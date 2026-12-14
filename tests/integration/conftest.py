import csv
import io
import json
import shutil
import urllib.request
from pathlib import Path
from types import TracebackType
from typing import Any, Self

import pytest

from scenarios import BlueprintCheck, SetWebResponse

REPO_ROOT = Path(__file__).resolve().parents[2]
BLUEPRINTS_DIR = Path(__file__).resolve().parent / "blueprints"
KEEP_DIR = REPO_ROOT / "tmp" / "integration"


class _FakeResponse:
    def __init__(self, body: bytes) -> None:
        self._body = body

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        return None


@pytest.fixture
def fake_web(monkeypatch: pytest.MonkeyPatch) -> SetWebResponse:
    """Replace urlopen; call the returned function to set the response body. No network is used."""
    body = {"text": ""}

    def fake_urlopen(url: str, *args: Any, **kwargs: Any) -> _FakeResponse:
        return _FakeResponse(body["text"].encode("utf-8"))

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)

    def set_response(text: str) -> None:
        body["text"] = text

    return set_response


def _parse(text: str, ext: str) -> Any:
    match ext:
        case "json":
            return json.loads(text)
        case "csv":
            return list(csv.reader(io.StringIO(text)))
        case _:
            return text.replace("\r\n", "\n")


def _blueprint_text(actual: str, ext: str) -> str:
    """Normalize what gets stored, so blueprints are readable in review."""
    if ext == "json":
        return json.dumps(json.loads(actual), indent=2, ensure_ascii=False) + "\n"
    return actual


@pytest.fixture
def blueprint_check(request: pytest.FixtureRequest) -> BlueprintCheck:
    """Compare an output file with its blueprint by content (exact text, parsed JSON, parsed CSV rows)."""
    keep = bool(request.config.getoption("--keep-files"))
    update = bool(request.config.getoption("--update-blueprints"))

    def check(actual_path: Path) -> None:
        actual = actual_path.read_text(encoding="utf-8")
        ext = actual_path.suffix.lstrip(".")
        blueprint = BLUEPRINTS_DIR / actual_path.name

        if keep:
            KEEP_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(actual_path, KEEP_DIR / actual_path.name)

        if update:
            BLUEPRINTS_DIR.mkdir(parents=True, exist_ok=True)
            blueprint.write_text(_blueprint_text(actual, ext), encoding="utf-8", newline="")
            return

        if not blueprint.exists():
            pytest.fail(f"Missing blueprint {blueprint}; run `pytest --update-blueprints` and review it.")

        expected = blueprint.read_text(encoding="utf-8")
        assert _parse(actual, ext) == _parse(expected, ext)

    return check
