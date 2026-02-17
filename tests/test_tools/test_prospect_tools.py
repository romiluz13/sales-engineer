"""Tests for prospect_tools."""

import json
import os

import pytest

from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.prospect_tools import (
    read_prospect_data,
    write_prospect_data,
    get_prospect_status,
)


@pytest.fixture
def prospect_env(tmp_path):
    """Create a prospect folder with manifest for testing."""
    manager = ProspectManager(data_dir=str(tmp_path))
    manifest = manager.create_prospect(
        "Acme Corp", website="https://acme.com", priority="high"
    )
    return str(tmp_path), "acme-corp", manifest


# --- read_prospect_data ---


def test_read_prospect_data_returns_json(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    # Write test data to a known file
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)
    research_dir = os.path.join(prospect_dir, "research")
    test_data = {"name": "Acme Corp", "website": "https://acme.com"}
    with open(os.path.join(research_dir, "company.json"), "w") as f:
        json.dump(test_data, f)

    result = read_prospect_data(prospect_id, "research/company.json", data_dir=data_dir)
    assert result == test_data


def test_read_prospect_data_missing_file(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    result = read_prospect_data(prospect_id, "research/company.json", data_dir=data_dir)
    assert result is None


def test_read_prospect_data_corrupt_json(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)
    filepath = os.path.join(prospect_dir, "research", "company.json")
    with open(filepath, "w") as f:
        f.write("{broken json!!")
    result = read_prospect_data(prospect_id, "research/company.json", data_dir=data_dir)
    assert result is None


def test_read_prospect_data_rejects_path_traversal(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    with pytest.raises(ValueError):
        read_prospect_data(prospect_id, "../../etc/passwd", data_dir=data_dir)


def test_read_prospect_data_rejects_absolute_path(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    with pytest.raises(ValueError):
        read_prospect_data(prospect_id, "/etc/passwd", data_dir=data_dir)


# --- write_prospect_data ---


def test_write_prospect_data_creates_file(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    test_data = [{"id": "pp-001", "category": "tech", "description": "Legacy stack"}]
    write_prospect_data(
        prospect_id, "research/pain_points.json", test_data, data_dir=data_dir
    )

    filepath = os.path.join(
        data_dir, "prospects", prospect_id, "research", "pain_points.json"
    )
    assert os.path.isfile(filepath)
    with open(filepath) as f:
        written = json.load(f)
    assert written == test_data


def test_write_prospect_data_overwrites_existing(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    write_prospect_data(
        prospect_id, "research/company.json", {"v": 1}, data_dir=data_dir
    )
    write_prospect_data(
        prospect_id, "research/company.json", {"v": 2}, data_dir=data_dir
    )
    result = read_prospect_data(prospect_id, "research/company.json", data_dir=data_dir)
    assert result == {"v": 2}


def test_write_prospect_data_rejects_path_traversal(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    with pytest.raises(ValueError):
        write_prospect_data(
            prospect_id, "../../../evil.json", {"x": 1}, data_dir=data_dir
        )


def test_write_prospect_data_rejects_absolute_path(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    with pytest.raises(ValueError):
        write_prospect_data(prospect_id, "/tmp/evil.json", {"x": 1}, data_dir=data_dir)


# --- get_prospect_status ---


def test_get_prospect_status_returns_summary(prospect_env):
    data_dir, prospect_id, _ = prospect_env
    status = get_prospect_status(prospect_id, data_dir=data_dir)
    assert status["id"] == "acme-corp"
    assert status["company_name"] == "Acme Corp"
    assert status["current_stage"] == "research"
    assert status["priority"] == "high"
    assert "stages_completed" in status
    assert "knowledge_graph" in status


def test_get_prospect_status_not_found(tmp_path):
    data_dir = str(tmp_path)
    os.makedirs(os.path.join(data_dir, "prospects"))
    result = get_prospect_status("nonexistent", data_dir=data_dir)
    assert result is None


def test_get_prospect_status_rejects_path_traversal(prospect_env):
    data_dir, _, _ = prospect_env
    with pytest.raises(ValueError):
        get_prospect_status("../config", data_dir=data_dir)
