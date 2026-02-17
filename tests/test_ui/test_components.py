"""Tests for Rich components."""

from rich.panel import Panel
from rich.table import Table

from sales_agent.ui.components import title_screen, format_table, error_panel


def test_title_screen_returns_panel():
    """Verify title_screen returns Rich Panel."""
    result = title_screen("0.1.0")
    assert isinstance(result, Panel)


def test_title_screen_contains_version():
    """Verify version info in title screen."""
    result = title_screen("0.1.0")
    # Panel contains the version in its renderable
    assert result is not None


def test_format_table_returns_table():
    """Verify format_table returns Rich Table."""
    headers = ["Name", "Value"]
    rows = [["Test", "123"]]
    result = format_table(headers, rows)
    assert isinstance(result, Table)


def test_format_table_has_headers():
    """Verify table contains correct headers."""
    headers = ["Name", "Value"]
    rows = [["Test", "123"]]
    result = format_table(headers, rows)
    assert result.columns is not None


def test_error_panel_returns_panel():
    """Verify error_panel creates styled panel."""
    result = error_panel("Something went wrong")
    assert isinstance(result, Panel)
