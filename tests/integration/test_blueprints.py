"""Full reports compared with reviewed blueprint files (one per formatter)."""

from pathlib import Path

import pytest

import export_handlers
from scenarios import (
    BLUEPRINT_SCENARIOS,
    INPUTS,
    BlueprintCheck,
    Scenario,
    SetWebResponse,
    WebInput,
    file_exporter,
    make_report,
)

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("scenario", BLUEPRINT_SCENARIOS, ids=lambda s: s.id)
def test_report_matches_blueprint(
    scenario: Scenario,
    tmp_path: Path,
    fake_web: SetWebResponse,
    capsysbinary: pytest.CaptureFixture[bytes],
    blueprint_check: BlueprintCheck,
) -> None:
    spec = INPUTS[scenario.input]
    if isinstance(spec, WebInput):
        fake_web(spec.text)

    out_path = tmp_path / scenario.filename
    if scenario.exporter == "stdout":
        report = make_report(scenario.formatter, scenario.content, spec, export_handlers.StdoutExporter({}))
        report.report()
        out_path.write_bytes(capsysbinary.readouterr().out)
    else:
        make_report(scenario.formatter, scenario.content, spec, file_exporter(out_path)).report()

    blueprint_check(out_path)
