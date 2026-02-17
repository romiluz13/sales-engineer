"""Tests for Orchestrator."""

import pytest

from sales_agent.config import Config
from sales_agent.core.orchestrator import Orchestrator
from sales_agent.core.prospect_manager import ProspectManager


@pytest.fixture
def orch_env(tmp_path):
    """Set up an orchestrator with a temp data directory and a prospect."""
    config = Config(data_dir=str(tmp_path))
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    orch = Orchestrator(config=config, prospect_manager=manager)
    return orch, manager


# --- H1: update_after_stage silently returns on missing prospect ---


def test_update_after_stage_raises_on_missing_prospect(orch_env):
    """update_after_stage should raise ValueError for nonexistent prospect."""
    orch, _ = orch_env
    with pytest.raises(ValueError, match="Prospect not found"):
        orch.update_after_stage("nonexistent-corp", "research")


def test_update_after_stage_works_for_existing_prospect(orch_env):
    """update_after_stage should succeed for existing prospect."""
    orch, manager = orch_env
    orch.update_after_stage("acme-corp", "research")
    manifest = manager.get_prospect("acme-corp")
    assert "research" in manifest.stages_completed
