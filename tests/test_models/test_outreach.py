"""Tests for outreach data models."""

from sales_agent.models.outreach import Cadence, CadenceStep, Activity, ABTest


def test_cadence_step_roundtrip():
    step = CadenceStep(
        step=1,
        day_offset=0,
        channel="email",
        persona_id="persona-001",
        template_id="email-001",
        subject="Quick question",
        scheduled_date="2026-02-10",
    )
    d = step.to_dict()
    restored = CadenceStep.from_dict(d)
    assert restored.step == 1
    assert restored.channel == "email"
    assert restored.status == "scheduled"


def test_cadence_roundtrip():
    cadence = Cadence(
        prospect_id="acme-corp",
        cadence_name="Acme Corp - Enterprise Outreach",
        start_date="2026-02-10",
        personas_targeted=["persona-001"],
        steps=[
            CadenceStep(
                step=1,
                day_offset=0,
                channel="email",
                persona_id="persona-001",
                template_id="email-001",
                subject="Quick question",
                scheduled_date="2026-02-10",
            )
        ],
        ab_tests=[
            ABTest(
                id="ab-001",
                variable="subject_line",
                variant_a="email-001",
                variant_b="email-001-alt",
                metric="reply_rate",
            )
        ],
    )
    d = cadence.to_dict()
    restored = Cadence.from_dict(d)
    assert restored.prospect_id == "acme-corp"
    assert len(restored.steps) == 1
    assert len(restored.ab_tests) == 1
    assert restored.ab_tests[0].winner is None


def test_activity_roundtrip():
    act = Activity(
        id="act-001",
        date="2026-02-10T09:00:00Z",
        channel="email",
        persona_id="persona-001",
        cadence_step=1,
        action="sent",
        content_ref="email-001",
        outcome="sent",
    )
    d = act.to_dict()
    restored = Activity.from_dict(d)
    assert restored.id == "act-001"
    assert restored.sentiment == "unknown"
