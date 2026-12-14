import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("blueprints", "integration test blueprints")
    group.addoption(
        "--keep-files",
        action="store_true",
        help="Copy integration test outputs to <repo>/tmp/integration/ for review.",
    )
    group.addoption(
        "--update-blueprints",
        action="store_true",
        help="Overwrite tests/integration/blueprints/ with the current outputs (review the git diff!).",
    )
