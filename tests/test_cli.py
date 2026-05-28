from typer.testing import CliRunner

from openindexability import __version__
from openindexability.cli import app

runner = CliRunner()


def test_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "audit" in result.output


def test_version():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_audit_requires_target():
    result = runner.invoke(app, ["audit"])
    # No target and no config -> exit code 2.
    assert result.exit_code == 2
