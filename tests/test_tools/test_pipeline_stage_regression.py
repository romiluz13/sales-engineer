"""Pipeline stage regression tests.

Verifies that STAGE_PREREQUISITES ordering is self-consistent:
- Each stage only requires files from earlier stages (no circular deps)
- Valid forward transitions through VALID_STAGES are accepted
- Invalid/unknown stage transitions are rejected
- STAGE_PREREQUISITES keys cover the expected workflow stages
"""

import os

import pytest

from sales_agent.tools.knowledge_graph_tools import STAGE_PREREQUISITES
from sales_agent.tools.pipeline_tools import (
    create_deal,
    update_deal_stage,
    VALID_STAGES,
)


# --- STAGE_PREREQUISITES structural tests ---

# The expected ordering of workflow stages
EXPECTED_STAGE_ORDER = [
    "research",
    "personas",
    "messaging",
    "outreach",
    "pipeline",
    "follow_ups",
]


def test_stage_prerequisites_covers_all_expected_stages():
    """STAGE_PREREQUISITES must define all expected workflow stages."""
    for stage in EXPECTED_STAGE_ORDER:
        assert (
            stage in STAGE_PREREQUISITES
        ), f"Stage '{stage}' missing from STAGE_PREREQUISITES"


def test_stage_prerequisites_no_extra_stages():
    """STAGE_PREREQUISITES should not contain unexpected stages."""
    for stage in STAGE_PREREQUISITES:
        assert (
            stage in EXPECTED_STAGE_ORDER
        ), f"Unexpected stage '{stage}' found in STAGE_PREREQUISITES"


def test_stage_prerequisites_no_circular_dependencies():
    """Each stage's prerequisites must only reference files from earlier stages.

    This prevents circular dependencies in the workflow.
    """
    stage_to_dirs = {}
    for stage in EXPECTED_STAGE_ORDER:
        # Map each stage to the directory prefix it owns
        # e.g., "research" owns "research/", "personas" owns "personas/"
        stage_to_dirs[stage] = stage if stage != "follow_ups" else "follow_ups"

    for i, stage in enumerate(EXPECTED_STAGE_ORDER):
        prereqs = STAGE_PREREQUISITES.get(stage, {})
        # Collect directory prefixes of earlier stages
        earlier_dirs = set()
        for earlier_stage in EXPECTED_STAGE_ORDER[:i]:
            earlier_dirs.add(stage_to_dirs[earlier_stage])

        for file_path in prereqs:
            dir_prefix = file_path.split("/")[0]
            assert dir_prefix in earlier_dirs, (
                f"Stage '{stage}' has prerequisite '{file_path}' from "
                f"directory '{dir_prefix}', which is not from an earlier stage. "
                f"Earlier stage dirs: {earlier_dirs}"
            )


def test_stage_prerequisites_research_has_no_prereqs():
    """Research is the first stage and must have no prerequisites."""
    assert STAGE_PREREQUISITES["research"] == {}


def test_stage_prerequisites_later_stages_have_prereqs():
    """All stages after research must have at least one prerequisite."""
    for stage in EXPECTED_STAGE_ORDER[1:]:
        assert (
            len(STAGE_PREREQUISITES[stage]) > 0
        ), f"Stage '{stage}' has no prerequisites but is not the first stage"


# --- Pipeline VALID_STAGES transition tests ---


def test_valid_forward_transitions(prospect_env):
    """Walking through stages in order should succeed."""
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Test Deal", data_dir=data_dir)

    # Walk forward through all stages (except closed_lost which is an alternate end)
    forward_path = ["discovery", "demo", "proposal", "negotiation", "closed_won"]
    for stage in forward_path:
        deal = update_deal_stage(
            prospect_id, stage, f"Advancing to {stage}", data_dir=data_dir
        )
        assert deal["current_stage"] == stage


def test_closed_lost_from_any_stage(prospect_env):
    """closed_lost should be reachable from any stage."""
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Test Deal", data_dir=data_dir)

    # From prospecting directly to closed_lost
    deal = update_deal_stage(
        prospect_id, "closed_lost", "Deal lost early", data_dir=data_dir
    )
    assert deal["current_stage"] == "closed_lost"


def test_invalid_stage_name_rejected(prospect_env):
    """Non-existent stage names must be rejected."""
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Test Deal", data_dir=data_dir)

    with pytest.raises(ValueError, match="Invalid stage"):
        update_deal_stage(prospect_id, "nonexistent", "Bad", data_dir=data_dir)


def test_empty_stage_name_rejected(prospect_env):
    """Empty stage name must be rejected."""
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Test Deal", data_dir=data_dir)

    with pytest.raises(ValueError, match="Invalid stage"):
        update_deal_stage(prospect_id, "", "Bad", data_dir=data_dir)


def test_valid_stages_list_ordering():
    """VALID_STAGES must follow the expected pipeline progression."""
    expected = [
        "prospecting",
        "discovery",
        "demo",
        "proposal",
        "negotiation",
        "closed_won",
        "closed_lost",
    ]
    assert (
        VALID_STAGES == expected
    ), f"VALID_STAGES order changed! Expected {expected}, got {VALID_STAGES}"


def test_stage_history_records_transitions(prospect_env):
    """Each transition must be recorded in stage_history.json."""
    from sales_agent.utils.file_io import read_json

    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Test Deal", data_dir=data_dir)

    update_deal_stage(prospect_id, "discovery", "First call", data_dir=data_dir)
    update_deal_stage(prospect_id, "demo", "Demo scheduled", data_dir=data_dir)

    history_path = os.path.join(
        data_dir, "prospects", prospect_id, "pipeline", "stage_history.json"
    )
    history = read_json(history_path)

    assert len(history["transitions"]) == 3  # initial + 2 transitions
    assert history["transitions"][0]["to_stage"] == "prospecting"
    assert history["transitions"][1]["from_stage"] == "prospecting"
    assert history["transitions"][1]["to_stage"] == "discovery"
    assert history["transitions"][2]["from_stage"] == "discovery"
    assert history["transitions"][2]["to_stage"] == "demo"
