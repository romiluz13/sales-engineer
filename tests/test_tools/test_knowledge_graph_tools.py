"""Tests for knowledge_graph_tools."""

import json
import os

import pytest

from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.tools.knowledge_graph_tools import (
    add_cross_reference,
    get_linked_data,
    get_stage_readiness,
)
from sales_agent.utils.file_io import read_json


@pytest.fixture
def prospect_env(tmp_path, sample_pain_points, sample_stakeholders):
    """Create a prospect with research data for testing cross-references."""
    manager = ProspectManager(data_dir=str(tmp_path))
    manager.create_prospect("Acme Corp")
    data_dir = str(tmp_path)
    prospect_dir = os.path.join(data_dir, "prospects", "acme-corp")

    with open(os.path.join(prospect_dir, "research", "pain_points.json"), "w") as f:
        json.dump(sample_pain_points, f)

    # Use only the first stakeholder (test expects only sth-001)
    with open(os.path.join(prospect_dir, "research", "stakeholders.json"), "w") as f:
        json.dump(sample_stakeholders[:1], f)

    return data_dir, "acme-corp"


# --- add_cross_reference ---


def test_add_cross_reference_updates_manifest(prospect_env):
    data_dir, prospect_id = prospect_env
    result = add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001.pain_points",
        relationship="informs",
        data_dir=data_dir,
    )
    assert result["id"].startswith("xref-")

    # Verify the cross-reference was persisted in manifest
    manifest_path = os.path.join(data_dir, "prospects", prospect_id, "manifest.json")
    manifest = read_json(manifest_path)
    xrefs = manifest["knowledge_graph"]["cross_references"]
    assert len(xrefs) >= 1
    found = any(
        xr.get("from_id") == "pp-001" and xr.get("to_id") == "persona-001.pain_points"
        for xr in xrefs
    )
    assert found


def test_add_cross_reference_generates_unique_ids(prospect_env):
    data_dir, prospect_id = prospect_env
    r1 = add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="informs",
        data_dir=data_dir,
    )
    r2 = add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/pain_points.json",
        from_id="pp-002",
        to_file="personas/personas.json",
        to_id="persona-002",
        relationship="informs",
        data_dir=data_dir,
    )
    assert r1["id"] != r2["id"]


def test_add_cross_reference_prospect_not_found(tmp_path):
    data_dir = str(tmp_path)
    os.makedirs(os.path.join(data_dir, "prospects"))
    with pytest.raises(FileNotFoundError):
        add_cross_reference(
            prospect_id="nonexistent",
            from_file="a.json",
            from_id="x",
            to_file="b.json",
            to_id="y",
            relationship="informs",
            data_dir=data_dir,
        )


# --- get_linked_data ---


def test_get_linked_data_outgoing(prospect_env):
    data_dir, prospect_id = prospect_env
    add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="informs",
        data_dir=data_dir,
    )
    links = get_linked_data(
        prospect_id=prospect_id,
        file="research/pain_points.json",
        item_id="pp-001",
        direction="outgoing",
        data_dir=data_dir,
    )
    assert len(links) == 1
    assert links[0]["to_id"] == "persona-001"


def test_get_linked_data_incoming(prospect_env):
    data_dir, prospect_id = prospect_env
    add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="informs",
        data_dir=data_dir,
    )
    links = get_linked_data(
        prospect_id=prospect_id,
        file="personas/personas.json",
        item_id="persona-001",
        direction="incoming",
        data_dir=data_dir,
    )
    assert len(links) == 1
    assert links[0]["from_id"] == "pp-001"


def test_get_linked_data_both_directions(prospect_env):
    data_dir, prospect_id = prospect_env
    add_cross_reference(
        prospect_id=prospect_id,
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="informs",
        data_dir=data_dir,
    )
    add_cross_reference(
        prospect_id=prospect_id,
        from_file="personas/personas.json",
        from_id="persona-001",
        to_file="messaging/value_props.json",
        to_id="vp-001",
        relationship="informs",
        data_dir=data_dir,
    )
    links = get_linked_data(
        prospect_id=prospect_id,
        file="personas/personas.json",
        item_id="persona-001",
        direction="both",
        data_dir=data_dir,
    )
    assert len(links) == 2


def test_get_linked_data_no_matches(prospect_env):
    data_dir, prospect_id = prospect_env
    links = get_linked_data(
        prospect_id=prospect_id,
        file="research/pain_points.json",
        item_id="pp-999",
        direction="outgoing",
        data_dir=data_dir,
    )
    assert links == []


# --- get_stage_readiness ---


def test_get_stage_readiness_research_always_ready(prospect_env):
    data_dir, prospect_id = prospect_env
    readiness = get_stage_readiness(prospect_id, "research", data_dir=data_dir)
    assert readiness["ready"] is True
    assert readiness["target_stage"] == "research"


def test_get_stage_readiness_personas_needs_research(prospect_env):
    data_dir, prospect_id = prospect_env
    # Fixture wrote pain_points.json and stakeholders.json but not company.json
    readiness = get_stage_readiness(prospect_id, "personas", data_dir=data_dir)
    assert readiness["target_stage"] == "personas"
    assert readiness["ready"] is False
    assert "Company research" in readiness["missing"]
    assert readiness["prerequisites"]["research/company.json"] is False
    assert readiness["prerequisites"]["research/stakeholders.json"] is True
    assert readiness["prerequisites"]["research/pain_points.json"] is True


def test_get_stage_readiness_messaging_needs_personas(prospect_env):
    data_dir, prospect_id = prospect_env
    readiness = get_stage_readiness(prospect_id, "messaging", data_dir=data_dir)
    assert readiness["target_stage"] == "messaging"
    assert readiness["ready"] is False
    assert len(readiness["missing"]) > 0


def test_get_stage_readiness_prospect_not_found(tmp_path):
    data_dir = str(tmp_path)
    os.makedirs(os.path.join(data_dir, "prospects"))
    with pytest.raises(FileNotFoundError):
        get_stage_readiness("nonexistent", "research", data_dir=data_dir)


# --- C3: Unknown stage should raise ValueError, not report "ready" ---


def test_get_stage_readiness_unknown_stage_raises(prospect_env):
    """Unknown stage name should raise ValueError, not silently report 'ready'."""
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Unknown stage"):
        get_stage_readiness(prospect_id, "nonexistent_stage", data_dir=data_dir)


def test_get_stage_readiness_empty_stage_raises(prospect_env):
    """Empty stage name should raise ValueError."""
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Unknown stage"):
        get_stage_readiness(prospect_id, "", data_dir=data_dir)


# --- H2: get_linked_data invalid direction should raise ValueError ---


def test_get_linked_data_invalid_direction_raises(prospect_env):
    """Invalid direction should raise ValueError, not silently return empty."""
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="direction"):
        get_linked_data(
            prospect_id=prospect_id,
            file="research/pain_points.json",
            item_id="pp-001",
            direction="sideways",
            data_dir=data_dir,
        )


def test_get_linked_data_empty_direction_raises(prospect_env):
    """Empty direction should raise ValueError."""
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="direction"):
        get_linked_data(
            prospect_id=prospect_id,
            file="research/pain_points.json",
            item_id="pp-001",
            direction="",
            data_dir=data_dir,
        )
