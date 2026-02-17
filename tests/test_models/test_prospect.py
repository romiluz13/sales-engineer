"""Tests for ProspectManifest model."""

from sales_agent.models.prospect import (
    ProspectManifest,
    PrimaryContact,
    KnowledgeGraphState,
    CrossReference,
)


def test_create_prospect_manifest_minimal():
    manifest = ProspectManifest(
        id="acme-corp",
        company_name="Acme Corporation",
    )
    assert manifest.id == "acme-corp"
    assert manifest.company_name == "Acme Corporation"
    assert manifest.current_stage == "research"
    assert manifest.priority == "medium"
    assert manifest.stages_completed == []
    assert manifest.tags == []
    assert manifest.website is None
    assert manifest.deal_value is None
    assert manifest.primary_contact is None


def test_create_prospect_manifest_full():
    contact = PrimaryContact(
        name="Jane Smith",
        title="VP Engineering",
        email="jane@acme.com",
    )
    manifest = ProspectManifest(
        id="acme-corp",
        company_name="Acme Corporation",
        website="https://acme.com",
        current_stage="personas",
        stages_completed=["research"],
        deal_value=100000,
        priority="high",
        tags=["enterprise", "saas"],
        primary_contact=contact,
    )
    assert manifest.website == "https://acme.com"
    assert manifest.deal_value == 100000
    assert manifest.priority == "high"
    assert manifest.primary_contact.name == "Jane Smith"


def test_prospect_manifest_to_dict():
    manifest = ProspectManifest(
        id="acme-corp",
        company_name="Acme Corporation",
    )
    d = manifest.to_dict()
    assert isinstance(d, dict)
    assert d["id"] == "acme-corp"
    assert d["company_name"] == "Acme Corporation"
    assert d["current_stage"] == "research"
    assert "created_at" in d
    assert "updated_at" in d
    assert "knowledge_graph" in d


def test_prospect_manifest_from_dict():
    data = {
        "id": "acme-corp",
        "company_name": "Acme Corporation",
        "website": "https://acme.com",
        "created_at": "2026-02-09T10:00:00Z",
        "updated_at": "2026-02-09T15:30:00Z",
        "current_stage": "research",
        "stages_completed": ["research"],
        "deal_value": None,
        "priority": "high",
        "tags": ["enterprise"],
        "primary_contact": {
            "name": "Jane Smith",
            "title": "VP Engineering",
            "email": "jane@acme.com",
        },
        "knowledge_graph": {
            "research_ready": True,
            "personas_ready": False,
            "messaging_ready": False,
            "outreach_active": False,
            "pipeline_active": False,
            "follow_ups_active": False,
            "last_activity": "2026-02-09T15:30:00Z",
            "cross_references": [],
        },
    }
    manifest = ProspectManifest.from_dict(data)
    assert manifest.id == "acme-corp"
    assert manifest.priority == "high"
    assert manifest.primary_contact.email == "jane@acme.com"
    assert manifest.knowledge_graph.research_ready is True


def test_prospect_manifest_roundtrip():
    contact = PrimaryContact(name="Jane", title="CTO", email="jane@test.com")
    manifest = ProspectManifest(
        id="test-co",
        company_name="Test Co",
        website="https://test.co",
        primary_contact=contact,
        priority="high",
        tags=["saas"],
    )
    d = manifest.to_dict()
    restored = ProspectManifest.from_dict(d)
    assert restored.id == manifest.id
    assert restored.company_name == manifest.company_name
    assert restored.primary_contact.email == contact.email
    assert (
        restored.knowledge_graph.research_ready
        == manifest.knowledge_graph.research_ready
    )


def test_knowledge_graph_state_defaults():
    kg = KnowledgeGraphState()
    assert kg.research_ready is False
    assert kg.personas_ready is False
    assert kg.messaging_ready is False
    assert kg.outreach_active is False
    assert kg.pipeline_active is False
    assert kg.follow_ups_active is False
    assert kg.cross_references == []


# --- C1: CrossReference model must use expanded format matching tools ---


def test_cross_reference_to_dict_expanded_format():
    """CrossReference.to_dict() must produce expanded format with all fields."""
    xref = CrossReference(
        id="xref-001",
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="informs",
        created_at="2026-02-09T10:00:00Z",
        created_by="system",
    )
    d = xref.to_dict()
    # Must have expanded keys, NOT compact "from"/"to"/"type"
    assert "id" in d
    assert "from_file" in d
    assert "from_id" in d
    assert "to_file" in d
    assert "to_id" in d
    assert "relationship" in d
    assert "created_at" in d
    assert "created_by" in d
    # Must NOT have compact keys
    assert "from" not in d
    assert "to" not in d
    assert "type" not in d


def test_cross_reference_from_dict_expanded_format():
    """CrossReference.from_dict() must parse expanded format."""
    data = {
        "id": "xref-001",
        "from_file": "research/pain_points.json",
        "from_id": "pp-001",
        "to_file": "personas/personas.json",
        "to_id": "persona-001",
        "relationship": "informs",
        "created_at": "2026-02-09T10:00:00Z",
        "created_by": "system",
    }
    xref = CrossReference.from_dict(data)
    assert xref.id == "xref-001"
    assert xref.from_file == "research/pain_points.json"
    assert xref.from_id == "pp-001"
    assert xref.to_file == "personas/personas.json"
    assert xref.to_id == "persona-001"
    assert xref.relationship == "informs"
    assert xref.created_at == "2026-02-09T10:00:00Z"
    assert xref.created_by == "system"


def test_cross_reference_roundtrip_expanded():
    """CrossReference roundtrip must preserve all expanded fields."""
    xref = CrossReference(
        id="xref-002",
        from_file="personas/personas.json",
        from_id="persona-001",
        to_file="messaging/value_props.json",
        to_id="vp-001",
        relationship="triggers",
        created_at="2026-02-09T11:00:00Z",
        created_by="persona_agent",
    )
    d = xref.to_dict()
    restored = CrossReference.from_dict(d)
    assert restored.id == xref.id
    assert restored.from_file == xref.from_file
    assert restored.from_id == xref.from_id
    assert restored.to_file == xref.to_file
    assert restored.to_id == xref.to_id
    assert restored.relationship == xref.relationship
    assert restored.created_at == xref.created_at
    assert restored.created_by == xref.created_by


def test_knowledge_graph_state_cross_references_expanded_format():
    """KnowledgeGraphState must serialize cross_references in expanded format."""
    xref = CrossReference(
        id="xref-001",
        from_file="research/pain_points.json",
        from_id="pp-001",
        to_file="personas/personas.json",
        to_id="persona-001",
        relationship="informs",
        created_at="2026-02-09T10:00:00Z",
        created_by="system",
    )
    kg = KnowledgeGraphState(cross_references=[xref])
    d = kg.to_dict()
    cr_dict = d["cross_references"][0]
    assert "from_file" in cr_dict
    assert "from_id" in cr_dict
    assert "from" not in cr_dict
