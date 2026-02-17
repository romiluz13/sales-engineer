"""Agent definitions for the multi-agent orchestrator.

Each agent is defined as a dict with: name, description, prompt_module,
tools, and model. These can be converted to SDK AgentDefinition objects
when the SDK API stabilises.
"""

from __future__ import annotations

from sales_agent.prompts import (
    orchestrator_prompt,
    research_prompt,
    persona_prompt,
    messaging_prompt,
    outreach_prompt,
    pipeline_prompt,
    followup_prompt,
)

AGENT_DEFINITIONS: dict[str, dict] = {
    "orchestrator": {
        "name": "orchestrator",
        "description": (
            "Lead Sales Agent: routes commands, manages workflow, "
            "synthesises results across all sales stages."
        ),
        "prompt_module": orchestrator_prompt,
        "tools": ["Task", "Read", "Glob", "mcp__sales__*"],
        "model": "haiku",
    },
    "researcher": {
        "name": "researcher",
        "description": (
            "Researches a prospect company: gathers company intel, "
            "industry context, stakeholder info, and pain points using Bright Data web scraping."
        ),
        "prompt_module": research_prompt,
        "tools": [
            "search_engine",
            "scrape_as_markdown",
            "scrape_batch",
            "Read",
            "Write",
            "mcp__brightdata__*",
            "mcp__sales__*",
        ],
        "model": "haiku",
    },
    "persona_builder": {
        "name": "persona_builder",
        "description": (
            "Builds detailed buyer personas and stakeholder maps from "
            "research data. Applies MEDDPICC framework."
        ),
        "prompt_module": persona_prompt,
        "tools": ["Read", "Write", "mcp__sales__*"],
        "model": "haiku",
    },
    "message_crafter": {
        "name": "message_crafter",
        "description": (
            "Creates personalized value propositions, email templates, "
            "call scripts, and objection handling based on personas."
        ),
        "prompt_module": messaging_prompt,
        "tools": ["Read", "Write", "mcp__sales__*"],
        "model": "haiku",
    },
    "outreach_planner": {
        "name": "outreach_planner",
        "description": (
            "Plans multi-channel outreach cadences, manages activity "
            "tracking, and configures A/B tests."
        ),
        "prompt_module": outreach_prompt,
        "tools": ["Read", "Write", "mcp__sales__*"],
        "model": "haiku",
    },
    "pipeline_manager": {
        "name": "pipeline_manager",
        "description": (
            "Tracks deal pipeline stages, maintains MEDDPICC score cards, "
            "and detects risk signals."
        ),
        "prompt_module": pipeline_prompt,
        "tools": ["Read", "Write", "mcp__sales__*", "mcp__kg__*"],
        "model": "haiku",
    },
    "followup_coordinator": {
        "name": "followup_coordinator",
        "description": (
            "Schedules and manages follow-ups, monitors trigger conditions, "
            "and suggests next touchpoints."
        ),
        "prompt_module": followup_prompt,
        "tools": ["Read", "Write", "mcp__sales__*"],
        "model": "haiku",
    },
}


def get_agent_definition(agent_name: str) -> dict:
    """Return the definition dict for a named agent.

    Raises KeyError if the agent name is not recognised.
    """
    return AGENT_DEFINITIONS[agent_name]


def get_subagent_definitions() -> dict[str, dict]:
    """Return all agent definitions except the orchestrator."""
    return {k: v for k, v in AGENT_DEFINITIONS.items() if k != "orchestrator"}
