"""Tests for outreach_agent."""

import json
import os

import pytest

from sales_agent.agents.outreach_agent import build_outreach_config, get_outreach_tools
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.prospect_tools import write_prospect_data
from sales_agent.tools.knowledge_graph_tools import add_cross_reference
from sales_agent.utils.file_io import read_json


@pytest.fixture
def prospect_with_messaging(tmp_path):
    """Create a prospect with messaging data for outreach planning."""
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    data_dir = str(tmp_path)
    prospect_id = "acme-corp"
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)

    # Persona data
    personas = [
        {
            "id": "persona-001",
            "name": "Jane Smith",
            "title": "VP of Engineering",
            "communication_preferences": {"channel": "email", "style": "data-driven"},
        },
    ]
    with open(os.path.join(prospect_dir, "personas", "personas.json"), "w") as f:
        json.dump(personas, f)

    # Messaging data
    email_templates = [
        {
            "id": "email-001",
            "persona_id": "persona-001",
            "sequence_position": 1,
            "type": "cold_outreach",
            "subject_line": "Modernizing your stack",
        },
        {
            "id": "email-002",
            "persona_id": "persona-001",
            "sequence_position": 2,
            "type": "follow_up",
            "subject_line": "Quick thought",
        },
    ]
    with open(
        os.path.join(prospect_dir, "messaging", "email_templates.json"), "w"
    ) as f:
        json.dump(email_templates, f)

    value_props = [
        {
            "persona_id": "persona-001",
            "primary_value_prop": "Reduce deployment time by 60%",
        },
    ]
    with open(os.path.join(prospect_dir, "messaging", "value_props.json"), "w") as f:
        json.dump(value_props, f)

    return data_dir, prospect_id, prospect_dir


# --- build_outreach_config ---


def test_build_outreach_config_returns_valid_dict(prospect_with_messaging):
    data_dir, prospect_id, prospect_dir = prospect_with_messaging
    config = build_outreach_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert "system_prompt" in config
    assert "model" in config
    assert "tools" in config
    assert "context" in config
    assert config["context"]["prospect_id"] == "acme-corp"


def test_build_outreach_config_uses_outreach_prompt(prospect_with_messaging):
    data_dir, prospect_id, prospect_dir = prospect_with_messaging
    config = build_outreach_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert (
        "outreach" in config["system_prompt"].lower()
        or "cadence" in config["system_prompt"].lower()
    )


def test_build_outreach_config_sets_model(prospect_with_messaging):
    data_dir, prospect_id, prospect_dir = prospect_with_messaging
    config = build_outreach_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert config["model"] == "haiku"


# --- get_outreach_tools ---


def test_get_outreach_tools_returns_expected_tools():
    tools = get_outreach_tools()

    assert "read_prospect_data" in tools
    assert "write_prospect_data" in tools
    assert "add_cross_reference" in tools
    assert "get_linked_data" in tools
    assert callable(tools["write_prospect_data"])


# --- Cadence generation simulation ---


def test_outreach_generates_cadence(prospect_with_messaging):
    """Simulate the outreach agent creating a cadence plan."""
    data_dir, prospect_id, prospect_dir = prospect_with_messaging

    cadence = {
        "prospect_id": "acme-corp",
        "cadence_name": "Acme Corp - Enterprise Outreach",
        "start_date": "2026-02-10",
        "personas_targeted": ["persona-001"],
        "steps": [
            {
                "step": 1,
                "day_offset": 0,
                "channel": "email",
                "persona_id": "persona-001",
                "template_id": "email-001",
                "subject": "Modernizing your stack",
                "status": "scheduled",
                "scheduled_date": "2026-02-10",
                "actual_date": None,
            },
            {
                "step": 2,
                "day_offset": 3,
                "channel": "linkedin",
                "persona_id": "persona-001",
                "template_id": None,
                "subject": "LinkedIn connect request",
                "status": "scheduled",
                "scheduled_date": "2026-02-13",
                "actual_date": None,
            },
            {
                "step": 3,
                "day_offset": 7,
                "channel": "email",
                "persona_id": "persona-001",
                "template_id": "email-002",
                "subject": "Quick thought",
                "status": "scheduled",
                "scheduled_date": "2026-02-17",
                "actual_date": None,
            },
        ],
        "ab_tests": [],
    }
    write_prospect_data(
        prospect_id, "outreach/cadence.json", cadence, data_dir=data_dir
    )

    # Cross-reference from messaging to outreach
    xref = add_cross_reference(
        prospect_id=prospect_id,
        from_file="messaging/email_templates.json",
        from_id="email-001",
        to_file="outreach/cadence.json",
        to_id="step-1",
        relationship="used_in",
        data_dir=data_dir,
        created_by="outreach_planner",
    )

    # Verify cadence
    cadence_data = read_json(os.path.join(prospect_dir, "outreach", "cadence.json"))
    assert cadence_data["cadence_name"] == "Acme Corp - Enterprise Outreach"
    assert len(cadence_data["steps"]) == 3
    assert cadence_data["steps"][0]["channel"] == "email"
    assert cadence_data["steps"][1]["channel"] == "linkedin"

    assert xref["created_by"] == "outreach_planner"


def test_outreach_config_context_includes_data_dir(prospect_with_messaging):
    data_dir, prospect_id, prospect_dir = prospect_with_messaging
    config = build_outreach_config(prospect_id, prospect_dir, data_dir=data_dir)
    assert config["context"]["data_dir"] == data_dir
