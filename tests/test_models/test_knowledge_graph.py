"""Tests for knowledge graph data models."""

from sales_agent.models.knowledge_graph import CrossReference, StageReadiness


def test_cross_reference_roundtrip():
    xref = CrossReference(
        id="xref-001",
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001.pain_points",
        relationship="informs",
        created_at="2026-02-09T10:00:00Z",
        created_by="persona_agent",
    )
    d = xref.to_dict()
    restored = CrossReference.from_dict(d)
    assert restored.id == "xref-001"
    assert restored.from_file == "research/pain_points.json"
    assert restored.relationship == "informs"
    assert restored.created_by == "persona_agent"


def test_stage_readiness_roundtrip():
    sr = StageReadiness(
        target_stage="personas",
        ready=False,
        prerequisites={
            "research/company.json": True,
            "research/pain_points.json": True,
            "research/stakeholders.json": False,
        },
        missing=["research/stakeholders.json"],
    )
    d = sr.to_dict()
    restored = StageReadiness.from_dict(d)
    assert restored.target_stage == "personas"
    assert restored.ready is False
    assert len(restored.missing) == 1
