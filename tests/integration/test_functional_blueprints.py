"""The functional version must produce the same blueprint reports as the OO version."""

from pathlib import Path
from typing import Any

import pytest
from scenarios import (
    BLUEPRINT_SCENARIOS,
    DATA_DIR,
    INPUTS,
    BlueprintCheck,
    FakeWeb,
    InputSpec,
    JsonInput,
    Scenario,
    WebInput,
)

from python_design_interview.stats_functional import report as functional

pytestmark = pytest.mark.integration

ALL_STATS = ["SUM", "AVG", "MEDIAN", "MIN", "MAX", "COUNT", "STDEV"]


def to_source(spec: InputSpec, fake_web: FakeWeb) -> dict[str, Any]:
    """Translate the shared scenario input into the functional version's source dict."""
    match spec:
        case JsonInput(file=file, key=key):
            return {"type": "json", "file": str(DATA_DIR / file), "key": key}
        case WebInput(text=text):
            fake_web(text)
            return {"type": "web", "min": 1000, "max": 2000}
    raise TypeError(f"Unknown input spec: {spec!r}")


@pytest.mark.parametrize("scenario", BLUEPRINT_SCENARIOS, ids=lambda s: s.id)
def test_functional_report_matches_blueprint(
    scenario: Scenario,
    tmp_path: Path,
    fake_web: FakeWeb,
    capsysbinary: pytest.CaptureFixture[bytes],
    blueprint_check: BlueprintCheck,
) -> None:
    out_path = tmp_path / scenario.filename
    target = {"type": "file", "path": str(out_path)} if scenario.exporter == "file" else {"type": "stdout"}

    functional.run_report(
        source=to_source(INPUTS[scenario.input], fake_web),
        stats=ALL_STATS,
        language=scenario.content,
        fmt=scenario.formatter,
        target=target,
    )
    if scenario.exporter == "stdout":
        out_path.write_bytes(capsysbinary.readouterr().out)

    blueprint_check(out_path)
