"""Utility commands (status, dashboard, setup, etc.)."""

import os

import typer

from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.ui.console import console
from sales_agent.ui.messages import error, info
from sales_agent.ui.components import format_table
from sales_agent.utils.slug import company_to_slug


def _get_data_dir() -> str:
    """Get the data directory from environment or default."""
    return os.getenv("SALES_AGENT_DATA_DIR", "data")


utility_app = typer.Typer(help="Utility commands.")


@utility_app.command("status")
def status(
    company_name: str = typer.Argument(..., help="Name of the company"),
) -> None:
    """Check prospect status."""
    try:
        data_dir = _get_data_dir()
        manager = ProspectManager(data_dir)

        slug = company_to_slug(company_name)
        manifest = manager.get_prospect(slug)

        if not manifest:
            error(f"Prospect '{company_name}' not found")
            raise typer.Exit(code=1)

        console.print(f"\n[bold cyan]Status for {company_name}[/bold cyan]")
        console.print(f"  ID: {manifest.id}")
        console.print(f"  Company: {manifest.company_name}")
        console.print(f"  Current Stage: {manifest.current_stage}")
        console.print(f"  Priority: {manifest.priority}")
        console.print(
            f"  Stages Completed: {', '.join(manifest.stages_completed) if manifest.stages_completed else 'None'}"
        )
        console.print()
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Failed to get status: {str(e)}")
        raise typer.Exit(code=1)


@utility_app.command("dashboard")
def dashboard() -> None:
    """Show pipeline dashboard."""
    try:
        data_dir = _get_data_dir()
        manager = ProspectManager(data_dir)

        prospects = manager.list_prospects()
        if not prospects:
            info(
                'No prospects found. Create one with: sales-agent prospect new "Company"'
            )
            return

        rows = []
        for prospect in prospects:
            rows.append(
                [prospect.company_name, prospect.priority, prospect.current_stage]
            )

        table = format_table(["Company", "Priority", "Stage"], rows)
        console.print(table)
    except Exception as e:
        error(f"Failed to show dashboard: {str(e)}")
        raise typer.Exit(code=1)
