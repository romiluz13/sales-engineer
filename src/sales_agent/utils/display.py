"""Output formatting helpers for CLI display."""

from __future__ import annotations


def print_banner(version: str = "0.1.0") -> str:
    """Return the welcome banner text."""
    return (
        f"\nSales Agent v{version}\n"
        "=" * 30 + "\n"
        "\n"
        "AI-powered B2B sales assistant.\n"
        "Type 'help' for commands, or just tell me what you need.\n"
    )


def print_table(headers: list[str], rows: list[list[str]]) -> str:
    """Format data as an aligned text table.

    Args:
        headers: Column header strings.
        rows: List of row data (each row is a list of strings).

    Returns:
        Formatted table string.
    """
    if not headers:
        return ""

    # Calculate column widths
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(widths):
                widths[i] = max(widths[i], len(str(cell)))

    # Build header line
    header_line = "  ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    separator = "  ".join("-" * w for w in widths)

    # Build rows
    lines = [header_line, separator]
    for row in rows:
        line = "  ".join(
            str(row[i]).ljust(widths[i]) if i < len(row) else " " * widths[i]
            for i in range(len(headers))
        )
        lines.append(line)

    return "\n".join(lines)


def print_status(
    prospect_id: str,
    company_name: str,
    stage: str,
    priority: str,
    stages_completed: list[str],
) -> str:
    """Format a prospect status summary."""
    completed = ", ".join(stages_completed) if stages_completed else "none"
    return (
        f"Prospect: {company_name} ({prospect_id})\n"
        f"  Stage:    {stage}\n"
        f"  Priority: {priority}\n"
        f"  Done:     {completed}\n"
    )


def format_prospect_summary(manifest: dict) -> str:
    """Format a manifest dict into a human-readable summary string."""
    name = manifest.get("company_name", "Unknown")
    pid = manifest.get("id", "?")
    stage = manifest.get("current_stage", "?")
    priority = manifest.get("priority", "?")
    completed = manifest.get("stages_completed", [])
    deal_value = manifest.get("deal_value")
    updated = manifest.get("updated_at", "?")

    lines = [
        f"{name} [{pid}]",
        f"  Stage: {stage} | Priority: {priority}",
        f"  Completed: {', '.join(completed) if completed else 'none'}",
    ]
    if deal_value is not None:
        lines.append(f"  Deal Value: ${deal_value:,.0f}")
    lines.append(f"  Last Updated: {updated}")
    return "\n".join(lines)
