"""Typer-based CLI entry point for Sales Agent."""

from __future__ import annotations

from sales_agent.tui.app import app


def cli() -> None:
    """Sales Agent - AI-powered B2B sales assistant."""
    app()
