"""Tests for followup_agent."""

import os

import pytest

from sales_agent.agents.followup_agent import build_followup_config, get_followup_tools
from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.pipeline_tools import create_deal
from sales_agent.tools.scheduling_tools import (
    schedule_followup,
    complete_followup,
    create_trigger,
    get_pending_followups,
)
from sales_agent.utils.file_io import read_json


@pytest.fixture
def prospect_with_pipeline(tmp_path):
    """Create a prospect with pipeline data for follow-up management."""
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    data_dir = str(tmp_path)
    prospect_id = "acme-corp"
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)

    # Create a deal
    create_deal(prospect_id, "Acme Corp - Enterprise", data_dir=data_dir)

    return data_dir, prospect_id, prospect_dir


# --- build_followup_config ---


def test_build_followup_config_returns_valid_dict(prospect_with_pipeline):
    data_dir, prospect_id, prospect_dir = prospect_with_pipeline
    config = build_followup_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert "system_prompt" in config
    assert "model" in config
    assert "tools" in config
    assert "context" in config
    assert config["context"]["prospect_id"] == "acme-corp"


def test_build_followup_config_uses_followup_prompt(prospect_with_pipeline):
    data_dir, prospect_id, prospect_dir = prospect_with_pipeline
    config = build_followup_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert (
        "follow-up" in config["system_prompt"].lower()
        or "follow up" in config["system_prompt"].lower()
    )


def test_build_followup_config_sets_model(prospect_with_pipeline):
    data_dir, prospect_id, prospect_dir = prospect_with_pipeline
    config = build_followup_config(prospect_id, prospect_dir, data_dir=data_dir)

    assert config["model"] == "haiku"


# --- get_followup_tools ---


def test_get_followup_tools_returns_expected_tools():
    tools = get_followup_tools()

    assert "read_prospect_data" in tools
    assert "write_prospect_data" in tools
    assert "schedule_followup" in tools
    assert "reschedule_followup" in tools
    assert "complete_followup" in tools
    assert "get_pending_followups" in tools
    assert "create_trigger" in tools
    assert "check_triggers" in tools
    assert callable(tools["schedule_followup"])
    assert callable(tools["check_triggers"])


# --- Follow-up management simulation ---


def test_followup_agent_schedules_and_completes(prospect_with_pipeline):
    """Simulate the follow-up agent scheduling and completing follow-ups."""
    data_dir, prospect_id, prospect_dir = prospect_with_pipeline

    # Schedule follow-ups
    fu1 = schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Follow up on discovery call, send case study",
        data_dir=data_dir,
    )
    fu2 = schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-15",
        "value_add",
        "linkedin",
        "Share industry report",
        data_dir=data_dir,
    )

    assert fu1["id"] == "fu-001"
    assert fu2["id"] == "fu-002"
    assert fu1["status"] == "pending"

    # Get pending
    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert len(pending) == 2
    assert pending[0]["due_date"] <= pending[1]["due_date"]

    # Complete one
    completed = complete_followup(
        prospect_id,
        "fu-001",
        "Sent case study, positive reply",
        data_dir=data_dir,
    )
    assert completed["status"] == "completed"
    assert completed["outcome"] == "Sent case study, positive reply"

    # Pending should now be 1
    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert len(pending) == 1
    assert pending[0]["id"] == "fu-002"

    # Verify completed log
    completed_path = os.path.join(prospect_dir, "follow_ups", "completed.json")
    completed_data = read_json(completed_path)
    assert len(completed_data["completed"]) == 1


def test_followup_agent_creates_triggers(prospect_with_pipeline):
    """Simulate the follow-up agent setting up triggers."""
    data_dir, prospect_id, prospect_dir = prospect_with_pipeline

    trig = create_trigger(
        prospect_id,
        "time_based",
        "No activity for 7+ days",
        "Send value-add content",
        "email",
        data_dir=data_dir,
    )

    assert trig["id"] == "trig-001"
    assert trig["active"] is True
    assert trig["type"] == "time_based"

    # Verify persisted
    triggers_data = read_json(os.path.join(prospect_dir, "follow_ups", "triggers.json"))
    assert len(triggers_data["triggers"]) == 1


def test_followup_config_context_includes_data_dir(prospect_with_pipeline):
    data_dir, prospect_id, prospect_dir = prospect_with_pipeline
    config = build_followup_config(prospect_id, prospect_dir, data_dir=data_dir)
    assert config["context"]["data_dir"] == data_dir
