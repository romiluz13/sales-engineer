"""Tests for persona data models."""

from sales_agent.models.persona import (
    Persona,
    CommunicationPreferences,
    Objection,
    StakeholderMap,
    MeddpiccQualification,
    MeddpiccDimension,
)


def test_persona_minimal():
    p = Persona(
        id="persona-001",
        name="Jane Smith",
        title="VP Engineering",
    )
    assert p.id == "persona-001"
    assert p.buying_role == "end_user"
    assert p.influence_level == "medium"
    assert p.engagement_priority == 1


def test_persona_roundtrip():
    p = Persona(
        id="persona-001",
        name="Jane Smith",
        title="VP Engineering",
        department="Engineering",
        seniority="VP",
        buying_role="champion",
        influence_level="high",
        communication_preferences=CommunicationPreferences(
            channel="email",
            style="data-driven",
            best_time="morning",
        ),
        pain_points=["pp-001", "pp-003"],
        goals=["Reduce deployment time by 50%"],
        kpis=["Deployment frequency"],
        likely_objections=[
            Objection(objection="We already have a solution", category="status_quo")
        ],
        messaging_angle="Focus on engineering velocity",
        engagement_priority=1,
        notes="Active on LinkedIn",
    )
    d = p.to_dict()
    restored = Persona.from_dict(d)
    assert restored.id == "persona-001"
    assert restored.buying_role == "champion"
    assert restored.communication_preferences.channel == "email"
    assert len(restored.likely_objections) == 1
    assert restored.likely_objections[0].category == "status_quo"


def test_stakeholder_map_roundtrip():
    sm = StakeholderMap(
        entries=[
            {
                "name": "Jane Smith",
                "title": "VP Engineering",
                "buying_role": "champion",
                "influence": "high",
                "priority": 1,
                "status": "engaged",
            }
        ],
        gaps=["No Economic Buyer identified"],
    )
    d = sm.to_dict()
    restored = StakeholderMap.from_dict(d)
    assert len(restored.entries) == 1
    assert restored.gaps == ["No Economic Buyer identified"]


def test_meddpicc_qualification_roundtrip():
    mq = MeddpiccQualification(
        metrics=MeddpiccDimension(
            score=7, evidence="Identified 2hr deploy time", gaps="Need dollar impact"
        ),
        economic_buyer=MeddpiccDimension(score=0, evidence="Not identified"),
        decision_criteria=MeddpiccDimension(score=3, evidence="Speed and reliability"),
        decision_process=MeddpiccDimension(score=1, evidence="Unknown"),
        identify_pain=MeddpiccDimension(score=8, evidence="3 pain points confirmed"),
        champion=MeddpiccDimension(score=5, evidence="Jane Smith likely champion"),
        competition=MeddpiccDimension(score=4, evidence="Rival Inc identified"),
        overall_score=28,
        qualification_status="moderate",
        recommended_actions=["Identify economic buyer"],
    )
    d = mq.to_dict()
    restored = MeddpiccQualification.from_dict(d)
    assert restored.overall_score == 28
    assert restored.metrics.score == 7
    assert restored.qualification_status == "moderate"
