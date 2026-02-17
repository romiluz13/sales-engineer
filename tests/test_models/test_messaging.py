"""Tests for messaging data models."""

from sales_agent.models.messaging import (
    ValueProp,
    SupportingPoint,
    EmailTemplate,
    CallScript,
    ObjectionHandler,
)


def test_value_prop_roundtrip():
    vp = ValueProp(
        persona_id="persona-001",
        primary_value_prop="Reduce deployment time by 80%",
        supporting_points=[
            SupportingPoint(
                point="Automated pipeline",
                evidence="Currently manual 2hr process",
                pain_ref="pp-001",
            )
        ],
        roi_statement="Save 100 engineering hours/month",
        differentiator="Only tool with zero-config setup",
    )
    d = vp.to_dict()
    restored = ValueProp.from_dict(d)
    assert restored.persona_id == "persona-001"
    assert len(restored.supporting_points) == 1
    assert restored.supporting_points[0].pain_ref == "pp-001"


def test_email_template_roundtrip():
    et = EmailTemplate(
        id="email-001",
        persona_id="persona-001",
        sequence_position=1,
        type="cold_outreach",
        subject_line="Quick question about your deploy process",
        subject_line_alt="Saw your DevOps posting",
        body="Hi Jane, ...",
        framework="PAS",
        call_to_action="15 min call this week?",
        personalization_tokens=["{{company_news}}", "{{pain_point}}"],
    )
    d = et.to_dict()
    restored = EmailTemplate.from_dict(d)
    assert restored.id == "email-001"
    assert restored.sequence_position == 1
    assert restored.framework == "PAS"


def test_call_script_roundtrip():
    cs = CallScript(
        id="script-001",
        persona_id="persona-001",
        opening="Hi Jane, this is ... I noticed ...",
        situation_questions=["How are you handling deployments today?"],
        problem_questions=["What happens when a deploy fails?"],
        implication_questions=["How does that affect your team velocity?"],
        need_payoff_questions=["What if deploys took 5 minutes?"],
        closing="Would a 15-min demo be worth your time?",
    )
    d = cs.to_dict()
    restored = CallScript.from_dict(d)
    assert restored.id == "script-001"
    assert len(restored.situation_questions) == 1


def test_objection_handler_roundtrip():
    oh = ObjectionHandler(
        persona_id="persona-001",
        objection="We already have a solution",
        category="status_quo",
        response_framework="feel-felt-found",
        response="I understand. Many customers felt the same...",
        proof_point="Case study: Acme reduced deploy time 80%",
        follow_up_question="What would it mean if deploys took 5 min?",
    )
    d = oh.to_dict()
    restored = ObjectionHandler.from_dict(d)
    assert restored.category == "status_quo"
    assert restored.response_framework == "feel-felt-found"
