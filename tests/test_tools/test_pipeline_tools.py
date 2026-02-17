"""Tests for pipeline_tools."""

import os

import pytest

from sales_agent.tools.pipeline_tools import (
    create_deal,
    update_deal_stage,
    score_meddpicc,
    detect_risk_signals,
    get_pipeline_summary,
)
from sales_agent.utils.file_io import read_json


# --- create_deal ---


def test_create_deal_creates_file(prospect_env):
    data_dir, prospect_id = prospect_env
    deal = create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)

    assert deal["prospect_id"] == "acme-corp"
    assert deal["deal_name"] == "Acme Enterprise"
    assert deal["current_stage"] == "prospecting"
    assert deal["created_at"] is not None

    deal_path = os.path.join(
        data_dir, "prospects", prospect_id, "pipeline", "deal.json"
    )
    assert os.path.isfile(deal_path)


def test_create_deal_initializes_stage_history(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)

    history_path = os.path.join(
        data_dir, "prospects", prospect_id, "pipeline", "stage_history.json"
    )
    history = read_json(history_path)
    assert len(history["transitions"]) == 1
    assert history["transitions"][0]["to_stage"] == "prospecting"


def test_create_deal_rejects_duplicate(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)

    with pytest.raises(FileExistsError):
        create_deal(prospect_id, "Acme Enterprise 2", data_dir=data_dir)


def test_create_deal_rejects_path_traversal(prospect_env):
    data_dir, _ = prospect_env
    with pytest.raises(ValueError):
        create_deal("../evil", "Bad Deal", data_dir=data_dir)


# --- update_deal_stage ---


def test_update_deal_stage_advances(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)

    deal = update_deal_stage(
        prospect_id, "discovery", "Had first meeting", data_dir=data_dir
    )
    assert deal["current_stage"] == "discovery"


def test_update_deal_stage_logs_history(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)
    update_deal_stage(
        prospect_id, "discovery", "First call completed", data_dir=data_dir
    )

    history_path = os.path.join(
        data_dir, "prospects", prospect_id, "pipeline", "stage_history.json"
    )
    history = read_json(history_path)
    assert len(history["transitions"]) == 2
    assert history["transitions"][1]["from_stage"] == "prospecting"
    assert history["transitions"][1]["to_stage"] == "discovery"
    assert history["transitions"][1]["reason"] == "First call completed"


def test_update_deal_stage_rejects_invalid_stage(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)

    with pytest.raises(ValueError, match="Invalid stage"):
        update_deal_stage(prospect_id, "invalid_stage", "reason", data_dir=data_dir)


def test_update_deal_stage_no_deal_raises(prospect_env):
    data_dir, prospect_id = prospect_env

    with pytest.raises(FileNotFoundError):
        update_deal_stage(prospect_id, "discovery", "reason", data_dir=data_dir)


# --- score_meddpicc ---


def test_score_meddpicc_creates_scorecard(prospect_env):
    data_dir, prospect_id = prospect_env
    scorecard = score_meddpicc(
        prospect_id, "identify_pain", 7, "Strong pain signals", data_dir=data_dir
    )

    assert scorecard["scores"]["identify_pain"]["score"] == 7
    assert scorecard["total_score"] == 7


def test_score_meddpicc_accumulates_scores(prospect_env):
    data_dir, prospect_id = prospect_env
    score_meddpicc(prospect_id, "identify_pain", 7, "Pain found", data_dir=data_dir)
    score_meddpicc(prospect_id, "champion", 5, "Jane engaged", data_dir=data_dir)
    scorecard = score_meddpicc(
        prospect_id, "metrics", 3, "Growth discussed", data_dir=data_dir
    )

    assert scorecard["total_score"] == 15
    assert scorecard["percentage"] == int((15 / 70) * 100)
    assert len(scorecard["scores"]) == 3


def test_score_meddpicc_qualification_levels(prospect_env):
    data_dir, prospect_id = prospect_env

    # Low score -> insufficient_data
    sc = score_meddpicc(prospect_id, "metrics", 2, "Low", data_dir=data_dir)
    assert sc["qualification"] == "insufficient_data"

    # Bump to weak
    sc = score_meddpicc(prospect_id, "identify_pain", 9, "Strong", data_dir=data_dir)
    assert sc["qualification"] == "insufficient_data" or sc["qualification"] == "weak"

    # Add more to reach moderate
    score_meddpicc(prospect_id, "champion", 8, "Strong", data_dir=data_dir)
    score_meddpicc(prospect_id, "economic_buyer", 6, "Identified", data_dir=data_dir)
    sc = score_meddpicc(prospect_id, "decision_criteria", 7, "Known", data_dir=data_dir)
    assert sc["qualification"] in ("moderate", "strong")


def test_score_meddpicc_rejects_invalid_category(prospect_env):
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Invalid MEDDPICC category"):
        score_meddpicc(prospect_id, "invalid_cat", 5, "evidence", data_dir=data_dir)


def test_score_meddpicc_rejects_out_of_range_score(prospect_env):
    data_dir, prospect_id = prospect_env
    with pytest.raises(ValueError, match="Score must be 0-10"):
        score_meddpicc(prospect_id, "metrics", 11, "too high", data_dir=data_dir)

    with pytest.raises(ValueError, match="Score must be 0-10"):
        score_meddpicc(prospect_id, "metrics", -1, "negative", data_dir=data_dir)


# --- detect_risk_signals ---


def test_detect_risk_signals_no_deal(prospect_env):
    data_dir, prospect_id = prospect_env
    risks = detect_risk_signals(prospect_id, data_dir=data_dir)

    assert len(risks["signals"]) >= 1
    types = [s["type"] for s in risks["signals"]]
    assert "no_next_step" in types


def test_detect_risk_signals_no_next_step(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Deal", data_dir=data_dir)

    risks = detect_risk_signals(prospect_id, data_dir=data_dir)
    types = [s["type"] for s in risks["signals"]]
    # Deal has no next_step set
    assert "no_next_step" in types


def test_detect_risk_signals_low_meddpicc(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Deal", data_dir=data_dir)
    score_meddpicc(prospect_id, "metrics", 1, "Very low", data_dir=data_dir)

    risks = detect_risk_signals(prospect_id, data_dir=data_dir)
    types = [s["type"] for s in risks["signals"]]
    assert "stalled" in types


def test_detect_risk_signals_persists(prospect_env):
    data_dir, prospect_id = prospect_env
    detect_risk_signals(prospect_id, data_dir=data_dir)

    risk_path = os.path.join(
        data_dir, "prospects", prospect_id, "pipeline", "risk_signals.json"
    )
    assert os.path.isfile(risk_path)


# --- get_pipeline_summary ---


def test_get_pipeline_summary_empty(prospect_env):
    data_dir, prospect_id = prospect_env
    summary = get_pipeline_summary(prospect_id, data_dir=data_dir)

    assert summary["prospect_id"] == "acme-corp"
    assert summary["deal"] is None
    assert summary["meddpicc"] is None
    assert summary["risks"] is None


def test_create_deal_close_probability_matches_model(prospect_env):
    """create_deal default close_probability must match Deal model default (20)."""
    from sales_agent.models.pipeline import Deal

    data_dir, prospect_id = prospect_env
    deal = create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)

    model_deal = Deal(prospect_id="test", deal_name="Test")
    assert deal["close_probability"] == model_deal.close_probability, (
        f"create_deal uses {deal['close_probability']} but Deal model uses "
        f"{model_deal.close_probability} -- these must be consistent"
    )


def test_get_pipeline_summary_with_data(prospect_env):
    data_dir, prospect_id = prospect_env
    create_deal(prospect_id, "Acme Deal", data_dir=data_dir)
    score_meddpicc(prospect_id, "metrics", 5, "Found metrics", data_dir=data_dir)
    detect_risk_signals(prospect_id, data_dir=data_dir)

    summary = get_pipeline_summary(prospect_id, data_dir=data_dir)
    assert summary["deal"]["deal_name"] == "Acme Deal"
    assert summary["meddpicc"]["total_score"] == 5
    assert summary["risks"] is not None
