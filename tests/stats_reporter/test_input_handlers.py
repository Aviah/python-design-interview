import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

import input_handlers
from exceptions import ExtractError, ResourceError

STATS_REPORTER_DIR = Path(input_handlers.__file__).parent


def _write_json(path: Path, data: object) -> str:
    path.write_text(json.dumps(data))
    return str(path)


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


# Bug #3: `if self._min:` treats a range starting at 0 as "no range".
def test_random_range_starting_at_zero() -> None:
    random.seed(0)
    nums = input_handlers.RandomInputHandler({"len": 50, "range": (0.0, 100.0)}).read()
    assert all(0.0 <= n <= 100.0 for n in nums)
    assert max(nums) > 1.0


def test_web_extract() -> None:
    handler = input_handlers.WebInputHandler({"min": 1, "max": 10})
    assert handler._extract("1\n2\n10\n") == [1.0, 2.0, 10.0]


# Bug #8: validation relies on `assert`, which `python -O` strips.
def test_json_not_a_list_under_optimize(tmp_path: Path) -> None:
    file = _write_json(tmp_path / "nums.json", {"numbers": [1.0]})
    code = f"import input_handlers; input_handlers.JsonInputHandler({{'file': {file!r}}}).read()"
    env = {**os.environ, "PYTHONPATH": str(STATS_REPORTER_DIR)}
    result = subprocess.run([sys.executable, "-O", "-c", code], env=env, capture_output=True, text=True)
    assert result.returncode != 0
    assert "ExtractError" in result.stderr
