"""Tests for status and message helpers."""

from sales_agent.ui.messages import success, warning, error, info
from sales_agent.ui.styles import ICON_SUCCESS, ICON_WARNING, ICON_ERROR, ICON_INFO


def test_success_message_includes_checkmark(capsys):
    """Verify success() prints ✓ symbol."""
    success("Operation successful")
    captured = capsys.readouterr()
    assert ICON_SUCCESS in captured.out


def test_warning_message_includes_icon(capsys):
    """Verify warning() prints ⚠ symbol."""
    warning("Warning detected")
    captured = capsys.readouterr()
    assert ICON_WARNING in captured.out


def test_error_message_includes_icon(capsys):
    """Verify error() prints ✗ symbol."""
    error("An error occurred")
    captured = capsys.readouterr()
    assert ICON_ERROR in captured.out


def test_info_message_includes_icon(capsys):
    """Verify info() prints ℹ symbol."""
    info("Information message")
    captured = capsys.readouterr()
    assert ICON_INFO in captured.out
