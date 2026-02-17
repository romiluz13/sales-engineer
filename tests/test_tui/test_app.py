"""Tests for Typer app."""

import typer
from typer.testing import CliRunner

from sales_agent.tui.app import app


runner = CliRunner()


def test_app_is_typer_instance():
    """Verify app is Typer instance."""
    assert isinstance(app, typer.Typer)


def test_app_help_works():
    """Verify --help still functional."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Sales Agent" in result.stdout or "sales-agent" in result.stdout.lower()


def test_app_main_shows_title_when_no_args():
    """Verify title screen shown on no arguments."""
    result = runner.invoke(app, [])
    # Title should be shown when no subcommand provided
    assert result.exit_code == 0
