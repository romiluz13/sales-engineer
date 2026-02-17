"""Prospect management commands."""

import os
from pathlib import Path

import typer

from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.ui.console import console
from sales_agent.ui.messages import success, error, info
from sales_agent.ui.components import format_table
from sales_agent.utils.slug import company_to_slug


def _get_data_dir() -> str:
    """Get the data directory from environment or default."""
    return os.getenv("SALES_AGENT_DATA_DIR", "data")


prospect_app = typer.Typer(help="Manage prospect accounts.")


@prospect_app.command("new")
def new(
    company_name: str = typer.Argument(..., help="Name of the company"),
    website: str = typer.Option(None, "--website", "-w", help="Company website URL"),
    priority: str = typer.Option(
        "medium", "--priority", "-p", help="Priority level (high, medium, low)"
    ),
) -> None:
    """Create a new prospect account."""
    try:
        data_dir = _get_data_dir()
        manager = ProspectManager(data_dir)

        manager.create_prospect(
            company_name, website=website or None, priority=priority
        )
        success(f"Created prospect: {company_name}")
    except FileExistsError:
        slug = company_to_slug(company_name)
        error(f"Prospect '{slug}' already exists")
        raise typer.Exit(code=1)
    except Exception as e:
        error(f"Failed to create prospect: {str(e)}")
        raise typer.Exit(code=1)


@prospect_app.command("list")
def list_prospects() -> None:
    """List all prospects."""
    try:
        data_dir = _get_data_dir()
        manager = ProspectManager(data_dir)
        prospects = manager.list_prospects()

        if not prospects:
            info(
                'No prospects found. Create one with: sales-agent prospect new "Company"'
            )
            return

        # Display as table
        rows = []
        for prospect in prospects:
            rows.append([prospect.company_name, prospect.priority, prospect.id])

        table = format_table(["Company", "Priority", "ID"], rows)
        console.print(table)
    except Exception as e:
        error(f"Failed to list prospects: {str(e)}")
        raise typer.Exit(code=1)


@prospect_app.command("select")
def select(
    company_name: str = typer.Argument(..., help="Name of the company to select"),
) -> None:
    """Select an active prospect."""
    try:
        slug = company_to_slug(company_name)
        data_dir = _get_data_dir()
        manager = ProspectManager(data_dir)

        # Verify prospect exists
        manifest = manager.get_prospect(slug)
        if manifest is None:
            error(f"Prospect '{company_name}' not found")
            raise typer.Exit(code=1)

        # Store active prospect in config
        config_path = Path(data_dir) / ".active"
        config_path.write_text(slug)

        success(f"Selected prospect: {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Failed to select prospect: {str(e)}")
        raise typer.Exit(code=1)
