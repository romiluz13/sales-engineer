"""Typer app instance and main routing."""

import typer

from sales_agent import __version__
from sales_agent.ui.components import title_screen
from sales_agent.ui.console import console
from sales_agent.tui.commands.prospect import prospect_app
from sales_agent.tui.commands.workflow import workflow_app
from sales_agent.tui.commands.utility import utility_app

app = typer.Typer(
    name="sales-agent",
    help="AI-powered B2B sales assistant",
    no_args_is_help=False,
)

# Add subcommand groups
app.add_typer(prospect_app, name="prospect")
app.add_typer(workflow_app, name="workflow")
app.add_typer(utility_app, name="utility")


def _get_data_dir() -> str:
    """Get the data directory from context or use default."""
    # We'll handle this per-command using an environment variable
    import os

    return os.getenv("SALES_AGENT_DATA_DIR", "data")


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    data_dir: str = typer.Option("data", help="Root data directory."),
) -> None:
    """Sales Agent - AI-powered B2B sales assistant."""
    import os

    os.environ["SALES_AGENT_DATA_DIR"] = data_dir
    ctx.ensure_object(dict)
    ctx.obj["data_dir"] = data_dir

    if ctx.invoked_subcommand is None:
        console.print(title_screen(__version__))
        console.print("\n[cyan]Quick Start:[/cyan]")
        console.print('  sales-agent prospect new "Company"')
        console.print('  sales-agent workflow research "Company"')
        console.print('  sales-agent status "Company"')
        console.print("\n[cyan]For help:[/cyan] sales-agent --help\n")


# Add direct commands for backward compatibility and convenience
@app.command("research")
def research(
    company_name: str = typer.Argument(None, help="Name of the company"),
    deep: bool = typer.Option(False, "--deep", help="Run deep research"),
) -> None:
    """Research a prospect company."""
    from sales_agent.tui.commands.workflow import research as research_cmd

    research_cmd(company_name, deep)


@app.command("personas")
def personas(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Build buyer personas."""
    from sales_agent.tui.commands.workflow import personas as personas_cmd

    personas_cmd(company_name)


@app.command("messaging")
def messaging(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Create sales messaging."""
    from sales_agent.tui.commands.workflow import messaging as messaging_cmd

    messaging_cmd(company_name)


@app.command("outreach")
def outreach(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Plan outreach cadence."""
    from sales_agent.tui.commands.workflow import outreach as outreach_cmd

    outreach_cmd(company_name)


@app.command("pipeline")
def pipeline(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Track pipeline."""
    from sales_agent.tui.commands.workflow import pipeline as pipeline_cmd

    pipeline_cmd(company_name)


@app.command("follow-ups")
def follow_ups(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Schedule follow-ups."""
    from sales_agent.tui.commands.workflow import follow_ups as follow_ups_cmd

    follow_ups_cmd(company_name)


@app.command("full-cycle")
def full_cycle(
    company_name: str = typer.Argument(None, help="Name of the company"),
) -> None:
    """Run all 6 sales stages."""
    from sales_agent.tui.commands.workflow import full_cycle as full_cycle_cmd

    full_cycle_cmd(company_name)


@app.command("status")
def status(
    company_name: str = typer.Argument(..., help="Name of the company"),
) -> None:
    """Check prospect status."""
    from sales_agent.tui.commands.utility import status as status_cmd

    status_cmd(company_name)


@app.command("dashboard")
def dashboard() -> None:
    """Show pipeline dashboard."""
    from sales_agent.tui.commands.utility import dashboard as dashboard_cmd

    dashboard_cmd()
