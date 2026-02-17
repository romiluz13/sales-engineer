"""Pipeline agent setup and configuration.

Prepares the pipeline agent's configuration and tools for use
with the orchestrator. The actual SDK agent construction is deferred
to the session layer to keep this module testable without the SDK.
"""

from __future__ import annotations

from typing import Any

from sales_agent.agents.definitions import get_agent_definition
from sales_agent.tools.prospect_tools import read_prospect_data, write_prospect_data
from sales_agent.tools.knowledge_graph_tools import add_cross_reference, get_linked_data
from sales_agent.tools.pipeline_tools import (
    create_deal,
    update_deal_stage,
    score_meddpicc,
    detect_risk_signals,
    get_pipeline_summary,
)


def build_pipeline_config(
    prospect_id: str,
    prospect_path: str,
    *,
    data_dir: str = "data",
) -> dict[str, Any]:
    """Build the configuration dict for a pipeline agent invocation.

    Args:
        prospect_id: The prospect slug.
        prospect_path: Absolute path to the prospect folder.
        data_dir: Root data directory.

    Returns:
        A dict with system_prompt, tools, model, and context.
    """
    definition = get_agent_definition("pipeline_manager")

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


def get_pipeline_tools(data_dir: str = "data") -> dict[str, Any]:
    """Return the tool functions available to the pipeline agent.

    Returns a dict mapping tool names to callables, suitable for
    registration with whatever tool-wrapping approach the SDK stabilises on.
    """
    return {
        "read_prospect_data": read_prospect_data,
        "write_prospect_data": write_prospect_data,
        "add_cross_reference": add_cross_reference,
        "get_linked_data": get_linked_data,
        "create_deal": create_deal,
        "update_deal_stage": update_deal_stage,
        "score_meddpicc": score_meddpicc,
        "detect_risk_signals": detect_risk_signals,
        "get_pipeline_summary": get_pipeline_summary,
    }
