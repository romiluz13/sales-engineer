"""Research agent setup and configuration.

Prepares the research agent's configuration and tools for use
with the orchestrator. The actual SDK agent construction is deferred
to the session layer to keep this module testable without the SDK.
"""

from __future__ import annotations

from typing import Any

from sales_agent.agents.definitions import get_agent_definition
from sales_agent.tools.prospect_tools import read_prospect_data, write_prospect_data
from sales_agent.tools.brightdata_tools import get_brightdata_tools


def build_research_config(
    prospect_id: str,
    prospect_path: str,
    *,
    data_dir: str = "data",
) -> dict[str, Any]:
    """Build the configuration dict for a research agent invocation.

    Args:
        prospect_id: The prospect slug.
        prospect_path: Absolute path to the prospect folder.
        data_dir: Root data directory.

    Returns:
        A dict with system_prompt, tools, model, and context.
    """
    definition = get_agent_definition("researcher")

    return {
        "system_prompt": definition["prompt_module"].SYSTEM_PROMPT,
        "model": definition["model"],
        "tools": definition["tools"],
        "description": definition["description"],
        "context": {
            "prospect_id": prospect_id,
            "prospect_path": prospect_path,
            "data_dir": data_dir,
        },
    }


def get_research_tools(data_dir: str = "data") -> dict[str, Any]:
    """Return the tool functions available to the research agent.

    Includes:
    - Prospect data I/O (read/write)
    - Bright Data web scraping and search (via MCP)

    Returns a dict mapping tool names to callables, suitable for
    registration with whatever tool-wrapping approach the SDK stabilises on.
    """
    tools = {
        "read_prospect_data": read_prospect_data,
        "write_prospect_data": write_prospect_data,
    }
    # Add Bright Data MCP tools for web research
    tools.update(get_brightdata_tools())
    return tools
