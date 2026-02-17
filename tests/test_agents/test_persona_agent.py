"""Tests for persona_agent."""

import json
import os

import pytest

from sales_agent.agents.persona_agent import build_persona_config, get_persona_tools
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.prospect_tools import write_prospect_data
from sales_agent.tools.knowledge_graph_tools import add_cross_reference
from sales_agent.utils.file_io import read_json


@pytest.fixture
def prospect_with_research(
    tmp_path, sample_company, sample_stakeholders, sample_pain_points
):
    """Create a prospect with research data for persona building."""
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    data_dir = str(tmp_path)
    prospect_id = "acme-corp"
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)

    with open(os.path.join(prospect_dir, "research", "company.json"), "w") as f:
        json.dump(sample_company, f)

    with open(os.path.join(prospect_dir, "research", "stakeholders.json"), "w") as f:
        json.dump(sample_stakeholders, f)

    with open(os.path.join(prospect_dir, "research", "pain_points.json"), "w") as f:
        json.dump(sample_pain_points, f)

    return data_dir, prospect_id, prospect_dir


# --- build_persona_config ---


def test_build_persona_config_returns_valid_dict(prospect_with_research):
    data_dir, prospect_id, prospect_dir = prospect_with_research
    config = build_persona_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert "system_prompt" in config
    assert "model" in config
    assert "tools" in config
    assert "description" in config
    assert "context" in config
    assert config["context"]["prospect_id"] == "acme-corp"


def test_build_persona_config_uses_persona_prompt(prospect_with_research):
    data_dir, prospect_id, prospect_dir = prospect_with_research
    config = build_persona_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert (
        "buyer persona" in config["system_prompt"].lower()
        or "persona" in config["system_prompt"].lower()
    )


def test_build_persona_config_sets_model(prospect_with_research):
    data_dir, prospect_id, prospect_dir = prospect_with_research
    config = build_persona_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert config["model"] == "haiku"


# --- get_persona_tools ---


def test_get_persona_tools_returns_expected_tools():
    tools = get_persona_tools()

    assert "read_prospect_data" in tools
    assert "write_prospect_data" in tools
    assert "add_cross_reference" in tools
    assert "get_linked_data" in tools
    assert callable(tools["read_prospect_data"])
    assert callable(tools["write_prospect_data"])


# --- Persona generation simulation ---


def test_persona_generates_data_and_crossrefs(prospect_with_research, sample_personas):
    """Simulate the persona agent writing personas.json, meddpicc.json, and cross-refs."""
    data_dir, prospect_id, prospect_dir = prospect_with_research

    # Simulate agent writing personas.json
    write_prospect_data(
        prospect_id, "personas/personas.json", sample_personas, data_dir=data_dir
    )

    # Simulate agent writing meddpicc.json
    meddpicc = {
        "metrics": {"score": 3, "evidence": "Growth metrics available"},
        "economic_buyer": {"identified": True, "name": "Bob Jones"},
        "identify_pain": {"score": 7, "pains": ["pp-001", "pp-002"]},
        "overall_score": 22,
        "qualification_status": "moderate",
    }
    write_prospect_data(
        prospect_id, "personas/meddpicc.json", meddpicc, data_dir=data_dir
    )

    # Simulate cross-references from research to personas
    xref1 = add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="informs",
        data_dir=data_dir,
        created_by="persona_builder",
    )
    xref2 = add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/stakeholders.json",
        from_id="sth-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="maps_to",
        data_dir=data_dir,
        created_by="persona_builder",
    )

    # Verify personas.json written correctly
    personas_data = read_json(os.path.join(prospect_dir, "personas", "personas.json"))
    assert len(personas_data) == 2
    assert personas_data[0]["id"] == "persona-001"
    assert personas_data[1]["buying_role"] == "economic_buyer"

    # Verify meddpicc.json written correctly
    meddpicc_data = read_json(os.path.join(prospect_dir, "personas", "meddpicc.json"))
    assert meddpicc_data["overall_score"] == 22

    # Verify cross-references exist
    assert xref1["id"].startswith("xref-")
    assert xref1["created_by"] == "persona_builder"
    assert xref2["relationship"] == "maps_to"

    # Verify cross-refs are persisted in manifest
    manifest = read_json(os.path.join(prospect_dir, "manifest.json"))
    xrefs = manifest["knowledge_graph"]["cross_references"]
    assert len(xrefs) == 2


def test_persona_config_context_includes_data_dir(prospect_with_research):
    data_dir, prospect_id, prospect_dir = prospect_with_research
    config = build_persona_config(prospect_id, prospect_dir, data_dir=data_dir)
    assert config["context"]["data_dir"] == data_dir
