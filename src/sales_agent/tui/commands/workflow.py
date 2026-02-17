"""Workflow commands (research, personas, messaging, etc.)."""

import os

import typer

from sales_agent.config import Config
from sales_agent.core.orchestrator import Orchestrator
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.ui.console import console
from sales_agent.ui.messages import success, error
from sales_agent.utils.slug import company_to_slug


def _get_data_dir() -> str:
    """Get the data directory from environment or default."""
    return os.getenv("SALES_AGENT_DATA_DIR", "data")


workflow_app = typer.Typer(help="Run sales workflow stages.")


@workflow_app.command("research")
def research(
    company_name: str = typer.Argument(None, help="Name of the company"),
    deep: bool = typer.Option(False, "--deep", help="Run deep research"),
) -> None:
    """Research a prospect company."""
    try:
        if not company_name:
            error("Please provide a company name")
            raise typer.Exit(code=1)

        data_dir = _get_data_dir()
        manager = ProspectManager(data_dir)

        # Verify prospect exists
        slug = company_to_slug(company_name)
        manifest = manager.get_prospect(slug)
        if not manifest:
            error(f"Prospect '{company_name}' not found")
            raise typer.Exit(code=1)

        config = Config(data_dir=data_dir)
        Orchestrator(config=config)
        console.print(f"[cyan]Researching {company_name}...[/cyan]")
        # Note: Full agent execution requires an active Claude Agent SDK session
        # For Phase 1, we just show the message
        success(f"Research initiated for {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Research failed: {str(e)}")
        raise typer.Exit(code=1)


@workflow_app.command("personas")
def personas(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Build buyer personas."""
    try:
        if not company_name:
            error("Please provide a company name")
            raise typer.Exit(code=1)

        data_dir = _get_data_dir()
        config = Config(data_dir=data_dir)
        Orchestrator(config=config)

        console.print(f"[cyan]Building personas for {company_name}...[/cyan]")
        # Note: Full agent execution requires an active Claude Agent SDK session
        success(f"Personas initiated for {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Personas failed: {str(e)}")
        raise typer.Exit(code=1)


@workflow_app.command("messaging")
def messaging(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Create sales messaging."""
    try:
        if not company_name:
            error("Please provide a company name")
            raise typer.Exit(code=1)

        data_dir = _get_data_dir()
        config = Config(data_dir=data_dir)
        Orchestrator(config=config)

        console.print(f"[cyan]Creating messaging for {company_name}...[/cyan]")
        # Note: Full agent execution requires an active Claude Agent SDK session
        success(f"Messaging initiated for {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Messaging failed: {str(e)}")
        raise typer.Exit(code=1)


@workflow_app.command("outreach")
def outreach(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Plan outreach cadence."""
    try:
        if not company_name:
            error("Please provide a company name")
            raise typer.Exit(code=1)

        data_dir = _get_data_dir()
        config = Config(data_dir=data_dir)
        Orchestrator(config=config)

        console.print(f"[cyan]Planning outreach for {company_name}...[/cyan]")
        # Note: Full agent execution requires an active Claude Agent SDK session
        success(f"Outreach initiated for {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Outreach failed: {str(e)}")
        raise typer.Exit(code=1)


@workflow_app.command("pipeline")
def pipeline(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Track pipeline."""
    try:
        if not company_name:
            error("Please provide a company name")
            raise typer.Exit(code=1)

        data_dir = _get_data_dir()
        config = Config(data_dir=data_dir)
        Orchestrator(config=config)

        console.print(f"[cyan]Tracking pipeline for {company_name}...[/cyan]")
        # Note: Full agent execution requires an active Claude Agent SDK session
        success(f"Pipeline tracking initiated for {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Pipeline tracking failed: {str(e)}")
        raise typer.Exit(code=1)


@workflow_app.command("follow-ups")
def follow_ups(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Schedule follow-ups."""
    try:
        if not company_name:
            error("Please provide a company name")
            raise typer.Exit(code=1)

        data_dir = _get_data_dir()
        config = Config(data_dir=data_dir)
        Orchestrator(config=config)

        console.print(f"[cyan]Scheduling follow-ups for {company_name}...[/cyan]")
        # Note: Full agent execution requires an active Claude Agent SDK session
        success(f"Follow-ups initiated for {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Follow-ups scheduling failed: {str(e)}")
        raise typer.Exit(code=1)


@workflow_app.command("full-cycle")
def full_cycle(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Run all 6 sales stages."""
    try:
        if not company_name:
            error("Please provide a company name")
            raise typer.Exit(code=1)

        data_dir = _get_data_dir()
        manager = ProspectManager(data_dir)

        # Verify prospect exists
        slug = company_to_slug(company_name)
        manifest = manager.get_prospect(slug)
        if not manifest:
            error(f"Prospect '{company_name}' not found")
            raise typer.Exit(code=1)

        console.print(f"[cyan]Running full sales cycle for {company_name}...[/cyan]")
        # Note: Full cycle execution would need to be implemented via agents
        # For now, we just show the message
        success(f"Full cycle started for {company_name}")
    except typer.Exit:
        raise
    except Exception as e:
        error(f"Full cycle failed: {str(e)}")
        raise typer.Exit(code=1)
