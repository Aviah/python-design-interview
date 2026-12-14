import io
import json
import os
import random
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import input_handlers
import pytest
from exceptions import ExtractError, ResourceError

STATS_REPORTER_DIR = Path(input_handlers.__file__).parent


def _write_json(path: Path, data: object) -> str:
    path.write_text(json.dumps(data))
    return str(path)


class _Response(io.BytesIO):
    """A urlopen stand-in: BytesIO is already a context manager with read()."""


def _record_urlopen(monkeypatch: pytest.MonkeyPatch, body: str) -> list[str]:
    urls: list[str] = []

    def fake_urlopen(url: str, *args: Any, **kwargs: Any) -> _Response:
        urls.append(url)
        return _Response(body.encode())

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    return urls


def test_web_url_and_read(monkeypatch: pytest.MonkeyPatch) -> None:
    urls = _record_urlopen(monkeypatch, "3\n7\n9\n")
    nums = input_handlers.WebInputHandler({"len": 5, "min": 1, "max": 9}).read()
    assert nums == [3.0, 7.0, 9.0]
    assert len(urls) == 1
    query = parse_qs(urlparse(urls[0]).query)
    assert (query["num"], query["min"], query["max"]) == (["5"], ["1"], ["9"])


def test_web_default_len(monkeypatch: pytest.MonkeyPatch) -> None:
    urls = _record_urlopen(monkeypatch, "1\n")
    input_handlers.WebInputHandler({"min": 1, "max": 9}).read()
    assert parse_qs(urlparse(urls[0]).query)["num"] == ["10"]


def test_random_default_len() -> None:
    assert len(input_handlers.RandomInputHandler({}).read()) == 100


def test_json_malformed_is_extract_error(tmp_path: Path) -> None:
    path = tmp_path / "nums.json"
    path.write_text("[1.0, 2.0,")
    with pytest.raises(ExtractError) as exc_info:
        input_handlers.JsonInputHandler({"file": str(path)}).read()
    assert isinstance(exc_info.value.__cause__, json.JSONDecodeError)


def test_json_missing_key(tmp_path: Path) -> None:
    file = _write_json(tmp_path / "nums.json", {"numbers": [1.0]})
    with pytest.raises(ExtractError):
        input_handlers.JsonInputHandler({"file": file, "key": "other"}).read()


def test_json_key_not_a_list(tmp_path: Path) -> None:
    file = _write_json(tmp_path / "nums.json", {"numbers": {"a": 1.0}})
    with pytest.raises(ExtractError):
        input_handlers.JsonInputHandler({"file": file, "key": "numbers"}).read()


def test_json_array(tmp_path: Path) -> None:
    file = _write_json(tmp_path / "nums.json", [1.0, 2.0, 3.0])
    assert input_handlers.JsonInputHandler({"file": file}).read() == [1.0, 2.0, 3.0]


def test_json_key(tmp_path: Path) -> None:
    file = _write_json(tmp_path / "nums.json", {"numbers": [4.0, 5.0]})
    handler = input_handlers.JsonInputHandler({"file": file, "key": "numbers"})
    assert handler.read() == [4.0, 5.0]


def test_json_missing_file(tmp_path: Path) -> None:
    handler = input_handlers.JsonInputHandler({"file": str(tmp_path / "missing.json")})
    with pytest.raises(ResourceError):
        handler.read()


def test_json_not_a_list(tmp_path: Path) -> None:
    file = _write_json(tmp_path / "nums.json", {"numbers": [1.0]})
    with pytest.raises(ExtractError):
        input_handlers.JsonInputHandler({"file": file}).read()


def test_random_default_range() -> None:
    random.seed(0)
    nums = input_handlers.RandomInputHandler({"len": 50}).read()
    assert len(nums) == 50
    assert all(0.0 <= n < 1.0 for n in nums)


def test_random_custom_range() -> None:
    random.seed(0)
    nums = input_handlers.RandomInputHandler({"len": 50, "range": (10.0, 20.0)}).read()
    assert len(nums) == 50
    assert all(10.0 <= n <= 20.0 for n in nums)


# A truthiness check (`if self._min:`) would treat a range starting at 0 as "no range".
def test_random_range_starting_at_zero() -> None:
    random.seed(0)
    nums = input_handlers.RandomInputHandler({"len": 50, "range": (0.0, 100.0)}).read()
    assert all(0.0 <= n <= 100.0 for n in nums)
    assert max(nums) > 1.0


def test_web_extract() -> None:
    handler = input_handlers.WebInputHandler({"min": 1, "max": 10})
    assert handler._extract("1\n2\n10\n") == [1.0, 2.0, 10.0]


# The type check must be a real raise: an `assert` would be stripped by `python -O`.
def test_json_not_a_list_under_optimize(tmp_path: Path) -> None:
    file = _write_json(tmp_path / "nums.json", {"numbers": [1.0]})
    code = f"import input_handlers; input_handlers.JsonInputHandler({{'file': {file!r}}}).read()"
    env = {**os.environ, "PYTHONPATH": str(STATS_REPORTER_DIR)}
    result = subprocess.run([sys.executable, "-O", "-c", code], env=env, capture_output=True, text=True, check=False)
    assert result.returncode != 0
    assert "ExtractError" in result.stderr
