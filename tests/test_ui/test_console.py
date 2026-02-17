"""Tests for Rich console singleton."""

import pytest
from rich.console import Console

from sales_agent.ui.console import console


def test_console_singleton_exists():
    """Verify Rich console is available."""
    assert console is not None
    assert isinstance(console, Console)


def test_console_print_does_not_raise():
    """Verify console.print() works without errors."""
    try:
        console.print("[green]✓ Test[/green]")
    except Exception as e:
        pytest.fail(f"console.print raised {e}")
