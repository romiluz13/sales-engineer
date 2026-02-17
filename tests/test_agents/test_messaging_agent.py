"""Tests for messaging_agent."""

import json
import os

import pytest

from sales_agent.agents.messaging_agent import (
    build_messaging_config,
    get_messaging_tools,
)
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.prospect_tools import write_prospect_data
from sales_agent.tools.knowledge_graph_tools import add_cross_reference
from sales_agent.utils.file_io import read_json


@pytest.fixture
def prospect_with_personas(tmp_path):
    """Create a prospect with research and persona data for messaging."""
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    data_dir = str(tmp_path)
    prospect_id = "acme-corp"
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)

    # Research data
    company = {"name": "Acme Corp", "industry": "SaaS"}
    with open(os.path.join(prospect_dir, "research", "company.json"), "w") as f:
        json.dump(company, f)

    pain_points = [
        {"id": "pp-001", "category": "tech", "description": "Legacy stack"},
    ]
    with open(os.path.join(prospect_dir, "research", "pain_points.json"), "w") as f:
        json.dump(pain_points, f)

    # Persona data
    personas = [
        {
            "id": "persona-001",
            "name": "Jane Smith",
            "title": "VP of Engineering",
            "buying_role": "champion",
            "pain_points": ["pp-001"],
            "likely_objections": [
                {"objection": "We already have a solution", "category": "status_quo"}
            ],
            "messaging_angle": "Focus on engineering velocity",
        },
    ]
    with open(os.path.join(prospect_dir, "personas", "personas.json"), "w") as f:
        json.dump(personas, f)

    meddpicc = {
        "metrics": {"score": 3, "evidence": "Revenue growth metrics"},
        "identify_pain": {"score": 7, "pains": ["pp-001"]},
        "overall_score": 22,
    }
    with open(os.path.join(prospect_dir, "personas", "meddpicc.json"), "w") as f:
        json.dump(meddpicc, f)

    return data_dir, prospect_id, prospect_dir


# --- build_messaging_config ---


def test_build_messaging_config_returns_valid_dict(prospect_with_personas):
    data_dir, prospect_id, prospect_dir = prospect_with_personas
    config = build_messaging_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert "system_prompt" in config
    assert "model" in config
    assert "tools" in config
    assert "context" in config
    assert config["context"]["prospect_id"] == "acme-corp"


def test_build_messaging_config_uses_messaging_prompt(prospect_with_personas):
    data_dir, prospect_id, prospect_dir = prospect_with_personas
    config = build_messaging_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert (
        "messaging" in config["system_prompt"].lower()
        or "value proposition" in config["system_prompt"].lower()
    )


def test_build_messaging_config_sets_model(prospect_with_personas):
    data_dir, prospect_id, prospect_dir = prospect_with_personas
    config = build_messaging_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert config["model"] == "haiku"


# --- get_messaging_tools ---


def test_get_messaging_tools_returns_expected_tools():
    tools = get_messaging_tools()

    assert "read_prospect_data" in tools
    assert "write_prospect_data" in tools
    assert "add_cross_reference" in tools
    assert "get_linked_data" in tools
    assert callable(tools["read_prospect_data"])


# --- Messaging generation simulation ---


def test_messaging_generates_email_templates_and_value_props(prospect_with_personas):
    """Simulate the messaging agent creating templates and value props."""
    data_dir, prospect_id, prospect_dir = prospect_with_personas

    # Simulate agent writing email templates
    email_templates = [
        {
            "id": "email-001",
            "persona_id": "persona-001",
            "sequence_position": 1,
            "type": "cold_outreach",
            "subject_line": "Modernizing your engineering stack",
            "body": "Hi Jane, noticed Acme is dealing with legacy challenges...",
            "framework": "PAS",
            "call_to_action": "15 min call this week?",
        },
        {
            "id": "email-002",
            "persona_id": "persona-001",
            "sequence_position": 2,
            "type": "follow_up",
            "subject_line": "Quick thought on engineering velocity",
            "body": "Jane, wanted to share a relevant case study...",
            "framework": "PAS",
            "call_to_action": "Worth a quick look?",
        },
    ]
    write_prospect_data(
        prospect_id,
        "messaging/email_templates.json",
        email_templates,
        data_dir=data_dir,
    )

    # Simulate agent writing value props
    value_props = [
        {
            "persona_id": "persona-001",
            "primary_value_prop": "Reduce deployment time by 60%",
            "supporting_points": [
                {
                    "point": "Automated pipeline",
                    "evidence": "Case study",
                    "pain_ref": "pp-001",
                }
            ],
            "roi_statement": "Save 200 engineering hours per quarter",
            "differentiator": "AI-powered migration path",
        },
    ]
    write_prospect_data(
        prospect_id, "messaging/value_props.json", value_props, data_dir=data_dir
    )

    # Simulate agent writing call scripts
    call_scripts = [
        {
            "persona_id": "persona-001",
            "opening": "Hi Jane, this is [name] from [company]...",
            "situation_questions": [
                "What does your current deployment process look like?"
            ],
            "problem_questions": ["What happens when a deployment fails?"],
            "implication_questions": ["How does that impact your team's velocity?"],
            "need_payoff_questions": ["What if you could deploy 3x faster?"],
            "closing": "Would it make sense to schedule a 20-minute demo?",
        },
    ]
    write_prospect_data(
        prospect_id, "messaging/call_scripts.json", call_scripts, data_dir=data_dir
    )

    # Cross-reference from personas to messaging
    xref = add_cross_reference(
        prospect_id=prospect_id,
        from_file="personas/personas.json",
        from_id="persona-001",
        to_file="messaging/email_templates.json",
        to_id="email-001",
        relationship="informs",
        data_dir=data_dir,
        created_by="message_crafter",
    )

    # Verify files
    templates = read_json(
        os.path.join(prospect_dir, "messaging", "email_templates.json")
    )
    assert len(templates) == 2
    assert templates[0]["type"] == "cold_outreach"

    props = read_json(os.path.join(prospect_dir, "messaging", "value_props.json"))
    assert len(props) == 1
    assert props[0]["persona_id"] == "persona-001"

    scripts = read_json(os.path.join(prospect_dir, "messaging", "call_scripts.json"))
    assert len(scripts) == 1

    assert xref["created_by"] == "message_crafter"


def test_messaging_config_context_includes_data_dir(prospect_with_personas):
    data_dir, prospect_id, prospect_dir = prospect_with_personas
    config = build_messaging_config(prospect_id, prospect_dir, data_dir=data_dir)
    assert config["context"]["data_dir"] == data_dir
