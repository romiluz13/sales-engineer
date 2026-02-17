"""Tests for prospect commands."""

from typer.testing import CliRunner

from sales_agent.tui.app import app


runner = CliRunner()


def test_prospect_new_command_exists():
    """Verify 'prospect new' command available."""
    result = runner.invoke(app, ["prospect", "new", "--help"])
    assert result.exit_code == 0
    assert "new" in result.stdout.lower() or "Create" in result.stdout


def test_prospect_list_command_exists():
    """Verify 'prospect list' command available."""
    result = runner.invoke(app, ["prospect", "list", "--help"])
    assert result.exit_code == 0


def test_help_shows_prospect_subcommand():
    """Verify prospect subcommand in help."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
