"""Tests for pipeline_agent."""

import json
import os

import pytest

from sales_agent.agents.pipeline_agent import build_pipeline_config, get_pipeline_tools
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.pipeline_tools import create_deal, score_meddpicc
from sales_agent.tools.knowledge_graph_tools import add_cross_reference
from sales_agent.utils.file_io import read_json


@pytest.fixture
def prospect_with_outreach(tmp_path):
    """Create a prospect with outreach data for pipeline management."""
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    data_dir = str(tmp_path)
    prospect_id = "acme-corp"
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)

    # Outreach data
    cadence = {
        "prospect_id": "acme-corp",
        "cadence_name": "Acme Corp - Enterprise Outreach",
        "steps": [
            {"step": 1, "channel": "email", "status": "sent"},
        ],
    }
    with open(os.path.join(prospect_dir, "outreach", "cadence.json"), "w") as f:
        json.dump(cadence, f)

    return data_dir, prospect_id, prospect_dir


# --- build_pipeline_config ---


def test_build_pipeline_config_returns_valid_dict(prospect_with_outreach):
    data_dir, prospect_id, prospect_dir = prospect_with_outreach
    config = build_pipeline_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert "system_prompt" in config
    assert "model" in config
    assert "tools" in config
    assert "context" in config
    assert config["context"]["prospect_id"] == "acme-corp"


def test_build_pipeline_config_uses_pipeline_prompt(prospect_with_outreach):
    data_dir, prospect_id, prospect_dir = prospect_with_outreach
    config = build_pipeline_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert (
        "pipeline" in config["system_prompt"].lower()
        or "meddpicc" in config["system_prompt"].lower()
    )


def test_build_pipeline_config_sets_model(prospect_with_outreach):
    data_dir, prospect_id, prospect_dir = prospect_with_outreach
    config = build_pipeline_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert config["model"] == "haiku"


# --- get_pipeline_tools ---


def test_get_pipeline_tools_returns_expected_tools():
    tools = get_pipeline_tools()

    assert "read_prospect_data" in tools
    assert "write_prospect_data" in tools
    assert "create_deal" in tools
    assert "update_deal_stage" in tools
    assert "score_meddpicc" in tools
    assert "detect_risk_signals" in tools
    assert "get_pipeline_summary" in tools
    assert "add_cross_reference" in tools
    assert callable(tools["create_deal"])
    assert callable(tools["score_meddpicc"])


# --- Pipeline management simulation ---


def test_pipeline_agent_creates_deal_and_scores(prospect_with_outreach):
    """Simulate the pipeline agent creating a deal and scoring MEDDPICC."""
    data_dir, prospect_id, prospect_dir = prospect_with_outreach

    # Create deal
    deal = create_deal(prospect_id, "Acme Corp - Enterprise License", data_dir=data_dir)
    assert deal["prospect_id"] == "acme-corp"
    assert deal["current_stage"] == "prospecting"

    # Score MEDDPICC categories
    score_meddpicc(
        prospect_id,
        "identify_pain",
        7,
        "Legacy stack causing 2h daily delays",
        data_dir=data_dir,
    )
    score_meddpicc(
        prospect_id, "champion", 5, "Jane Smith actively engaged", data_dir=data_dir
    )
    scorecard = score_meddpicc(
        prospect_id, "metrics", 3, "Growth metrics discussed", data_dir=data_dir
    )

    assert scorecard["total_score"] == 15
    assert scorecard["scores"]["identify_pain"]["score"] == 7
    assert scorecard["scores"]["champion"]["score"] == 5

    # Cross-reference from outreach to pipeline
    xref = add_cross_reference(
        prospect_id=prospect_id,
        from_file="outreach/cadence.json",
        from_id="step-1",
        to_file="pipeline/deal.json",
        to_id="acme-corp",
        relationship="triggers",
        data_dir=data_dir,
        created_by="pipeline_manager",
    )

    assert xref["created_by"] == "pipeline_manager"

    # Verify deal persisted
    deal_data = read_json(os.path.join(prospect_dir, "pipeline", "deal.json"))
    assert deal_data["deal_name"] == "Acme Corp - Enterprise License"

    # Verify stage history
    history = read_json(os.path.join(prospect_dir, "pipeline", "stage_history.json"))
    assert len(history["transitions"]) == 1
    assert history["transitions"][0]["to_stage"] == "prospecting"


def test_pipeline_config_context_includes_data_dir(prospect_with_outreach):
    data_dir, prospect_id, prospect_dir = prospect_with_outreach
    config = build_pipeline_config(prospect_id, prospect_dir, data_dir=data_dir)
    assert config["context"]["data_dir"] == data_dir
