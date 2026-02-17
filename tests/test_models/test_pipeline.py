"""Tests for pipeline data models."""

from sales_agent.models.pipeline import (
    Deal,
    MeddpiccScore,
    MeddpiccScoreItem,
    RiskSignal,
    StageTransition,
)


def test_deal_roundtrip():
    deal = Deal(
        prospect_id="acme-corp",
        deal_name="Acme Corp - Enterprise License",
        current_stage="discovery",
    )
    d = deal.to_dict()
    restored = Deal.from_dict(d)
    assert restored.prospect_id == "acme-corp"
    assert restored.current_stage == "discovery"
    assert restored.close_probability == 20
    assert restored.owner == "User"


def test_deal_stages():
    deal = Deal(prospect_id="acme-corp", deal_name="Test")
    assert "prospecting" in deal.stages
    assert "closed_won" in deal.stages


def test_meddpicc_score_roundtrip():
    score = MeddpiccScore(
        prospect_id="acme-corp",
        scores={
            "metrics": MeddpiccScoreItem(
                score=3, max_score=10, evidence="Some", action_needed="Quantify"
            ),
            "economic_buyer": MeddpiccScoreItem(
                score=0, max_score=10, evidence="Not identified"
            ),
            "decision_criteria": MeddpiccScoreItem(score=2, max_score=10),
            "decision_process": MeddpiccScoreItem(score=1, max_score=10),
            "identify_pain": MeddpiccScoreItem(
                score=7, max_score=10, evidence="3 pains found"
            ),
            "champion": MeddpiccScoreItem(score=5, max_score=10),
            "competition": MeddpiccScoreItem(score=4, max_score=10),
        },
        total_score=22,
        max_score=70,
        percentage=31,
        qualification="weak",
        top_3_actions=["Identify economic buyer"],
    )
    d = score.to_dict()
    restored = MeddpiccScore.from_dict(d)
    assert restored.total_score == 22
    assert restored.scores["metrics"].score == 3


def test_risk_signal_roundtrip():
    rs = RiskSignal(
        id="risk-001",
        detected_at="2026-02-09T10:00:00Z",
        type="stalled",
        severity="high",
        description="No activity for 10+ days",
        evidence="Last activity was 2026-01-30",
        recommended_action="Send value-add content",
    )
    d = rs.to_dict()
    restored = RiskSignal.from_dict(d)
    assert restored.id == "risk-001"
    assert restored.resolved is False


def test_stage_transition_roundtrip():
    st = StageTransition(
        from_stage="prospecting",
        to_stage="discovery",
        timestamp="2026-02-09T10:00:00Z",
        reason="Discovery call scheduled",
    )
    d = st.to_dict()
    restored = StageTransition.from_dict(d)
    assert restored.from_stage == "prospecting"
    assert restored.to_stage == "discovery"
