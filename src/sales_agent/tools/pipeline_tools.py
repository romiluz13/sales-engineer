"""Pipeline management tools.

Plain Python functions that can be wrapped as MCP server tools later.
Manages deal records, stage transitions, MEDDPICC scoring, and risk detection.
"""

from __future__ import annotations

import os

from sales_agent.utils.file_io import read_json, write_json
from sales_agent.utils.paths import prospect_dir as _prospect_dir
from sales_agent.utils.timestamps import now_iso


VALID_STAGES = [
    "prospecting",
    "discovery",
    "demo",
    "proposal",
    "negotiation",
    "closed_won",
    "closed_lost",
]

VALID_MEDDPICC_CATEGORIES = [
    "metrics",
    "economic_buyer",
    "decision_criteria",
    "decision_process",
    "identify_pain",
    "champion",
    "competition",
]


def create_deal(
    prospect_id: str,
    deal_name: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Create a new deal record for a prospect.

    Args:
        prospect_id: The prospect slug.
        deal_name: Human-readable deal name.
        data_dir: Root data directory.

    Returns:
        The created deal dict.

    Raises:
        ValueError: If prospect_id is invalid.
        FileExistsError: If a deal already exists.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)
    deal_path = os.path.join(prospect_path, "pipeline", "deal.json")

    existing = read_json(deal_path)
    if existing is not None:
        raise FileExistsError(f"Deal already exists for prospect '{prospect_id}'")

    ts = now_iso()
    deal = {
        "prospect_id": prospect_id,
        "deal_name": deal_name,
        "current_stage": "prospecting",
        "stages": VALID_STAGES,
        "deal_value_arr": None,
        "close_probability": 20,
        "expected_close_date": None,
        "days_in_current_stage": 0,
        "stage_entered_date": ts,
        "next_step": None,
        "next_step_date": None,
        "owner": "User",
        "created_at": ts,
        "updated_at": ts,
    }

    write_json(deal_path, deal)

    # Initialize stage history
    history_path = os.path.join(prospect_path, "pipeline", "stage_history.json")
    history = {
        "transitions": [
            {
                "from_stage": None,
                "to_stage": "prospecting",
                "reason": "Deal created",
                "timestamp": ts,
            }
        ]
    }
    write_json(history_path, history)

    return deal


def update_deal_stage(
    prospect_id: str,
    new_stage: str,
    reason: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Advance (or change) the deal stage.

    Args:
        prospect_id: The prospect slug.
        new_stage: Target stage name.
        reason: Why the stage is being changed.
        data_dir: Root data directory.

    Returns:
        The updated deal dict.

    Raises:
        ValueError: If new_stage is not a valid stage or prospect_id is invalid.
        FileNotFoundError: If the deal does not exist.
    """
    if new_stage not in VALID_STAGES:
        raise ValueError(f"Invalid stage: {new_stage!r}. Valid stages: {VALID_STAGES}")

    prospect_path = _prospect_dir(prospect_id, data_dir)
    deal_path = os.path.join(prospect_path, "pipeline", "deal.json")
    deal = read_json(deal_path)
    if deal is None:
        raise FileNotFoundError(f"No deal found for prospect '{prospect_id}'")

    ts = now_iso()
    old_stage = deal["current_stage"]
    deal["current_stage"] = new_stage
    deal["stage_entered_date"] = ts
    deal["days_in_current_stage"] = 0
    deal["updated_at"] = ts

    write_json(deal_path, deal)

    # Append to stage history
    history_path = os.path.join(prospect_path, "pipeline", "stage_history.json")
    history = read_json(history_path) or {"transitions": []}
    history["transitions"].append(
        {
            "from_stage": old_stage,
            "to_stage": new_stage,
            "reason": reason,
            "timestamp": ts,
        }
    )
    write_json(history_path, history)

    return deal


def score_meddpicc(
    prospect_id: str,
    category: str,
    score: int,
    evidence: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Update a MEDDPICC category score for a prospect.

    Args:
        prospect_id: The prospect slug.
        category: MEDDPICC category to score.
        score: Score value (0-10).
        evidence: Evidence supporting the score.
        data_dir: Root data directory.

    Returns:
        The full updated MEDDPICC scorecard dict.

    Raises:
        ValueError: If category is invalid or score is out of range.
    """
    if category not in VALID_MEDDPICC_CATEGORIES:
        raise ValueError(
            f"Invalid MEDDPICC category: {category!r}. "
            f"Valid categories: {VALID_MEDDPICC_CATEGORIES}"
        )
    if not (0 <= score <= 10):
        raise ValueError(f"Score must be 0-10, got {score}")

    prospect_path = _prospect_dir(prospect_id, data_dir)
    score_path = os.path.join(prospect_path, "pipeline", "meddpicc_score.json")

    scorecard = read_json(score_path)
    if scorecard is None:
        scorecard = {
            "prospect_id": prospect_id,
            "scored_at": now_iso(),
            "scores": {},
            "total_score": 0,
            "max_score": 70,
            "percentage": 0,
            "qualification": "insufficient_data",
            "top_3_actions": [],
        }

    scores = scorecard.setdefault("scores", {})
    scores[category] = {
        "score": score,
        "max": 10,
        "evidence": evidence,
        "action_needed": "" if score >= 7 else f"Strengthen {category} evidence",
    }

    # Recalculate totals
    total = sum(s.get("score", 0) for s in scores.values())
    scorecard["total_score"] = total
    pct = int((total / 70) * 100) if 70 > 0 else 0
    scorecard["percentage"] = pct

    if pct >= 70:
        scorecard["qualification"] = "strong"
    elif pct >= 45:
        scorecard["qualification"] = "moderate"
    elif pct >= 20:
        scorecard["qualification"] = "weak"
    else:
        scorecard["qualification"] = "insufficient_data"

    scorecard["scored_at"] = now_iso()
    write_json(score_path, scorecard)

    return scorecard


def detect_risk_signals(
    prospect_id: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Analyze prospect data and detect risk signals.

    Args:
        prospect_id: The prospect slug.
        data_dir: Root data directory.

    Returns:
        Dict with signals list.

    Raises:
        ValueError: If prospect_id is invalid.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)

    signals: list[dict] = []
    ts = now_iso()

    # Check deal existence
    deal_path = os.path.join(prospect_path, "pipeline", "deal.json")
    deal = read_json(deal_path)
    if deal is None:
        signals.append(
            {
                "id": "risk-001",
                "detected_at": ts,
                "type": "no_next_step",
                "severity": "high",
                "description": "No deal record found",
                "evidence": "pipeline/deal.json does not exist",
                "recommended_action": "Create a deal record to track this prospect",
                "resolved": False,
            }
        )
    else:
        # Check for missing next step
        if not deal.get("next_step"):
            signals.append(
                {
                    "id": f"risk-{len(signals)+1:03d}",
                    "detected_at": ts,
                    "type": "no_next_step",
                    "severity": "medium",
                    "description": "Deal has no defined next step",
                    "evidence": "next_step field is empty",
                    "recommended_action": "Define a clear next action with date",
                    "resolved": False,
                }
            )

    # Check MEDDPICC score
    score_path = os.path.join(prospect_path, "pipeline", "meddpicc_score.json")
    scorecard = read_json(score_path)
    if scorecard is not None:
        if scorecard.get("percentage", 0) < 20:
            signals.append(
                {
                    "id": f"risk-{len(signals)+1:03d}",
                    "detected_at": ts,
                    "type": "stalled",
                    "severity": "high",
                    "description": "MEDDPICC qualification is very low",
                    "evidence": f"Score: {scorecard.get('percentage', 0)}%",
                    "recommended_action": "Focus on identifying economic buyer and quantifying pain",
                    "resolved": False,
                }
            )

    # Check for missing activity log
    activity_path = os.path.join(prospect_path, "outreach", "activity_log.json")
    activity_log = read_json(activity_path)
    if activity_log is None or not activity_log.get("activities"):
        signals.append(
            {
                "id": f"risk-{len(signals)+1:03d}",
                "detected_at": ts,
                "type": "stalled",
                "severity": "medium",
                "description": "No outreach activities recorded",
                "evidence": "activity_log.json is empty or missing",
                "recommended_action": "Begin outreach cadence execution",
                "resolved": False,
            }
        )

    risk_data = {"signals": signals}

    # Persist risk signals
    risk_path = os.path.join(prospect_path, "pipeline", "risk_signals.json")
    write_json(risk_path, risk_data)

    return risk_data


def get_pipeline_summary(
    prospect_id: str,
    *,
    data_dir: str = "data",
) -> dict:
    """Return a combined summary of deal, MEDDPICC score, and risk signals.

    Args:
        prospect_id: The prospect slug.
        data_dir: Root data directory.

    Returns:
        Dict with deal, meddpicc, and risks keys.

    Raises:
        ValueError: If prospect_id is invalid.
    """
    prospect_path = _prospect_dir(prospect_id, data_dir)

    deal = read_json(os.path.join(prospect_path, "pipeline", "deal.json"))
    meddpicc = read_json(os.path.join(prospect_path, "pipeline", "meddpicc_score.json"))
    risks = read_json(os.path.join(prospect_path, "pipeline", "risk_signals.json"))

    return {
        "prospect_id": prospect_id,
        "deal": deal,
        "meddpicc": meddpicc,
        "risks": risks,
    }
