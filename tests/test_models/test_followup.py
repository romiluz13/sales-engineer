"""Tests for follow-up data models."""

from sales_agent.models.followup import FollowUp, Trigger, CompletedFollowUp


def test_followup_roundtrip():
    fu = FollowUp(
        id="fu-001",
        prospect_id="acme-corp",
        persona_id="persona-001",
        due_date="2026-02-12",
        type="post_meeting",
        channel="email",
        priority="high",
        context="Follow up on discovery call",
        suggested_content="Hi Jane, great call today...",
    )
    d = fu.to_dict()
    restored = FollowUp.from_dict(d)
    assert restored.id == "fu-001"
    assert restored.status == "pending"
    assert restored.created_by == "system"


def test_trigger_roundtrip():
    t = Trigger(
        id="trig-001",
        prospect_id="acme-corp",
        type="time_based",
        condition="No activity for 7+ days",
        action="Send value-add content",
        channel="email",
    )
    d = t.to_dict()
    restored = Trigger.from_dict(d)
    assert restored.id == "trig-001"
    assert restored.active is True
    assert restored.fired_count == 0


def test_completed_followup_roundtrip():
    cfu = CompletedFollowUp(
        id="fu-001",
        prospect_id="acme-corp",
        persona_id="persona-001",
        completed_date="2026-02-12T14:00:00Z",
        type="post_meeting",
        channel="email",
        outcome="Replied positively, meeting scheduled",
    )
    d = cfu.to_dict()
    restored = CompletedFollowUp.from_dict(d)
    assert restored.id == "fu-001"
    assert restored.outcome == "Replied positively, meeting scheduled"
