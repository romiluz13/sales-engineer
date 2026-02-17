"""Shared test fixtures for tool tests."""

import pytest

from sales_agent.core.prospect_manager import ProspectManager


@pytest.fixture
def prospect_env(tmp_path):
    """Create a prospect folder for testing.

    Returns:
        Tuple of (data_dir, prospect_id) where data_dir is the root
        data directory string and prospect_id is "acme-corp".
    """
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    return str(tmp_path), "acme-corp"
