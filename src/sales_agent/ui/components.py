"""Reusable Rich components for terminal UI."""

from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from sales_agent.ui.styles import COLOR_ACCENT


def title_screen(version: str) -> Panel:
    """Return ASCII art title screen as Rich Panel.

    Args:
        version: Version string to display

    Returns:
        Rich Panel with styled title screen
    """
    title_text = Text()
    title_text.append("🎯 SALES AGENT\n", style="bold cyan")
    title_text.append("AI-Powered B2B Sales Assistant\n", style="cyan")
    title_text.append(f"v{version} (Beta)", style="dim cyan")

    panel = Panel(
        title_text,
        title="Sales Agent",
        border_style=COLOR_ACCENT,
    )
    return panel


def format_table(headers: list, rows: list) -> Table:
    """Format data as Rich Table with styling.

    Args:
        headers: List of column headers
        rows: List of row data (each row is a list)

    Returns:
        Rich Table with styled data
    """
    table = Table(show_header=True, header_style="bold cyan")

    for header in headers:
        table.add_column(header)

    for row in rows:
        table.add_row(*[str(cell) for cell in row])

    return table


def error_panel(message: str) -> Panel:
    """Wrap error in styled panel.

    Args:
        message: Error message text

    Returns:
        Rich Panel with error styling
    """
    panel = Panel(
        message,
        title="[red]Error[/red]",
        border_style="red",
    )
    return panel
