"""Status and message display helpers."""

from sales_agent.ui.console import console
from sales_agent.ui.styles import (
    ICON_ERROR,
    ICON_INFO,
    ICON_SUCCESS,
    ICON_WARNING,
    STATUS_ERROR,
    STATUS_INFO,
    STATUS_SUCCESS,
    STATUS_WARNING,
)


def success(msg: str) -> None:
    """Print success message with green checkmark.

    Args:
        msg: Message text to display
    """
    console.print(f"[{STATUS_SUCCESS}]{ICON_SUCCESS}[/{STATUS_SUCCESS}] {msg}")


def warning(msg: str) -> None:
    """Print warning message with yellow icon.

    Args:
        msg: Message text to display
    """
    console.print(f"[{STATUS_WARNING}]{ICON_WARNING}[/{STATUS_WARNING}] {msg}")


def error(msg: str) -> None:
    """Print error message with red X.

    Args:
        msg: Message text to display
    """
    console.print(f"[{STATUS_ERROR}]{ICON_ERROR}[/{STATUS_ERROR}] {msg}")


def info(msg: str) -> None:
    """Print info message with blue icon.

    Args:
        msg: Message text to display
    """
    console.print(f"[{STATUS_INFO}]{ICON_INFO}[/{STATUS_INFO}] {msg}")
