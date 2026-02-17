"""Full-cycle integration tests.

Tests the complete workflow: prospect creation -> research -> personas ->
messaging -> outreach -> pipeline -> follow-ups, verifying knowledge graph
cross-references and manifest stage progression at each step.
"""

import os

import pytest

from sales_agent.core.prospect_manager import ProspectManager
from sales_agent.core.orchestrator import Orchestrator
from sales_agent.config import Config
from sales_agent.agents.research_agent import build_research_config, get_research_tools
from sales_agent.agents.persona_agent import build_persona_config, get_persona_tools
from sales_agent.agents.messaging_agent import (
    build_messaging_config,
    get_messaging_tools,
)
from sales_agent.agents.outreach_agent import build_outreach_config, get_outreach_tools
from sales_agent.agents.pipeline_agent import build_pipeline_config, get_pipeline_tools
from sales_agent.agents.followup_agent import build_followup_config, get_followup_tools
from sales_agent.tools.prospect_tools import write_prospect_data, read_prospect_data
from sales_agent.tools.knowledge_graph_tools import (
    add_cross_reference,
    get_linked_data,
    get_stage_readiness,
)
from sales_agent.tools.pipeline_tools import (
    create_deal,
    update_deal_stage,
    score_meddpicc,
    detect_risk_signals,
    get_pipeline_summary,
)
from sales_agent.tools.scheduling_tools import (
    schedule_followup,
    complete_followup,
    create_trigger,
    check_triggers,
    get_pending_followups,
)
from sales_agent.utils.file_io import read_json


@pytest.fixture
def full_env(tmp_path):
    """Create a full environment with config and prospect."""
    data_dir = str(tmp_path)
    config = Config(data_dir=data_dir)
    manager = ProspectManager(data_dir=data_dir)
    manager.create_prospect("Acme Corp", website="https://acme.com", priority="high")
    prospect_id = "acme-corp"
    prospect_dir = os.path.join(data_dir, "prospects", prospect_id)
    orchestrator = Orchestrator(config=config, prospect_manager=manager)

    return {
        "data_dir": data_dir,
        "config": config,
        "manager": manager,
        "orchestrator": orchestrator,
        "prospect_id": prospect_id,
        "prospect_dir": prospect_dir,
    }


# --- Stage 1: Prospect Creation ---


def test_prospect_creation(full_env):
    """Verify prospect folder structure and manifest."""
    prospect_dir = full_env["prospect_dir"]
    full_env["data_dir"]

    assert os.path.isdir(prospect_dir)
    assert os.path.isfile(os.path.join(prospect_dir, "manifest.json"))

    for subdir in [
        "research",
        "personas",
        "messaging",
        "outreach",
        "pipeline",
        "follow_ups",
    ]:
        assert os.path.isdir(os.path.join(prospect_dir, subdir))

    manifest = read_json(os.path.join(prospect_dir, "manifest.json"))
    assert manifest["id"] == "acme-corp"
    assert manifest["company_name"] == "Acme Corp"
    assert manifest["current_stage"] == "research"


# --- Stage 2: Research ---


def test_research_stage(full_env):
    """Simulate research agent producing research data."""
    data_dir = full_env["data_dir"]
    prospect_id = full_env["prospect_id"]
    prospect_dir = full_env["prospect_dir"]

    # Build config
    config = build_research_config(prospect_id, prospect_dir, data_dir=data_dir)
    assert config["system_prompt"] is not None

    tools = get_research_tools()
    assert "read_prospect_data" in tools

    # Simulate research output
    company = {
        "name": "Acme Corp",
        "industry": "Enterprise SaaS",
        "size": "500-1000 employees",
        "website": "https://acme.com",
        "annual_revenue": "$50M",
    }
    write_prospect_data(
        prospect_id, "research/company.json", company, data_dir=data_dir
    )

    stakeholders = [
        {"id": "sth-001", "name": "Jane Smith", "title": "VP Engineering"},
        {"id": "sth-002", "name": "Bob Jones", "title": "CTO"},
        {"id": "sth-003", "name": "Alice Lee", "title": "CFO"},
    ]
    write_prospect_data(
        prospect_id, "research/stakeholders.json", stakeholders, data_dir=data_dir
    )

    pain_points = [
        {
            "id": "pp-001",
            "category": "tech",
            "description": "Legacy stack slowing delivery",
        },
        {
            "id": "pp-002",
            "category": "business",
            "description": "High engineering costs",
        },
        {
            "id": "pp-003",
            "category": "process",
            "description": "Manual deployment process",
        },
    ]
    write_prospect_data(
        prospect_id, "research/pain_points.json", pain_points, data_dir=data_dir
    )

    # Verify files
    assert (
        read_prospect_data(prospect_id, "research/company.json", data_dir=data_dir)
        is not None
    )
    assert (
        len(
            read_prospect_data(
                prospect_id, "research/stakeholders.json", data_dir=data_dir
            )
        )
        == 3
    )
    assert (
        len(
            read_prospect_data(
                prospect_id, "research/pain_points.json", data_dir=data_dir
            )
        )
        == 3
    )

    # Check persona stage readiness
    readiness = get_stage_readiness(prospect_id, "personas", data_dir=data_dir)
    assert readiness["ready"] is True


# --- Stage 3: Personas ---


def test_personas_stage(full_env):
    """Simulate persona agent building from research data."""
    data_dir = full_env["data_dir"]
    prospect_id = full_env["prospect_id"]
    prospect_dir = full_env["prospect_dir"]

    # Prep research data
    write_prospect_data(
        prospect_id, "research/company.json", {"name": "Acme Corp"}, data_dir=data_dir
    )
    write_prospect_data(
        prospect_id,
        "research/stakeholders.json",
        [
            {"id": "sth-001", "name": "Jane Smith", "title": "VP Engineering"},
        ],
        data_dir=data_dir,
    )
    write_prospect_data(
        prospect_id,
        "research/pain_points.json",
        [
            {"id": "pp-001", "category": "tech", "description": "Legacy stack"},
        ],
        data_dir=data_dir,
    )

    # Build config
    config = build_persona_config(prospect_id, prospect_dir, data_dir=data_dir)
    assert (
        "persona" in config["description"].lower()
        or "persona" in config["system_prompt"].lower()
    )

    tools = get_persona_tools()
    assert "add_cross_reference" in tools

    # Simulate persona output
    personas = [
        {
            "id": "persona-001",
            "name": "Jane Smith",
            "title": "VP of Engineering",
            "buying_role": "champion",
            "influence_level": "high",
            "pain_points": ["pp-001"],
            "engagement_priority": 1,
        },
    ]
    write_prospect_data(
        prospect_id, "personas/personas.json", personas, data_dir=data_dir
    )

    meddpicc = {
        "metrics": {"score": 3, "evidence": "Revenue data available"},
        "identify_pain": {"score": 7, "pains": ["pp-001"]},
        "champion": {"identified": True, "name": "Jane Smith"},
        "overall_score": 22,
    }
    write_prospect_data(
        prospect_id, "personas/meddpicc.json", meddpicc, data_dir=data_dir
    )

    # Cross-references
    add_cross_reference(
        prospect_id,
        "research/pain_points.json",
        "pp-001",
        "personas/personas.json",
        "persona-001",
        "informs",
        data_dir=data_dir,
        created_by="persona_builder",
    )
    add_cross_reference(
        prospect_id,
        "research/stakeholders.json",
        "sth-001",
        "personas/personas.json",
        "persona-001",
        "maps_to",
        data_dir=data_dir,
        created_by="persona_builder",
    )

    # Verify cross-references
    links = get_linked_data(
        prospect_id,
        "personas/personas.json",
        "persona-001",
        "incoming",
        data_dir=data_dir,
    )
    assert len(links) == 2

    # Check messaging readiness
    readiness = get_stage_readiness(prospect_id, "messaging", data_dir=data_dir)
    assert readiness["ready"] is True


# --- Stage 4: Messaging ---


def test_messaging_stage(full_env):
    """Simulate messaging agent creating templates from persona data."""
    data_dir = full_env["data_dir"]
    prospect_id = full_env["prospect_id"]
    prospect_dir = full_env["prospect_dir"]

    # Prep persona data
    write_prospect_data(
        prospect_id,
        "personas/personas.json",
        [
            {
                "id": "persona-001",
                "name": "Jane Smith",
                "buying_role": "champion",
                "pain_points": ["pp-001"],
            },
        ],
        data_dir=data_dir,
    )
    write_prospect_data(
        prospect_id, "personas/meddpicc.json", {"overall_score": 22}, data_dir=data_dir
    )

    build_messaging_config(prospect_id, prospect_dir, data_dir=data_dir)
    tools = get_messaging_tools()
    assert "write_prospect_data" in tools

    # Simulate messaging output
    email_templates = [
        {
            "id": "email-001",
            "persona_id": "persona-001",
            "type": "cold_outreach",
            "subject_line": "Modernize your stack",
        },
        {
            "id": "email-002",
            "persona_id": "persona-001",
            "type": "follow_up",
            "subject_line": "Quick thought",
        },
    ]
    write_prospect_data(
        prospect_id,
        "messaging/email_templates.json",
        email_templates,
        data_dir=data_dir,
    )

    value_props = [
        {
            "persona_id": "persona-001",
            "primary_value_prop": "Cut deployment time 60%",
            "pain_ref": "pp-001",
        },
    ]
    write_prospect_data(
        prospect_id, "messaging/value_props.json", value_props, data_dir=data_dir
    )

    # Cross-reference
    add_cross_reference(
        prospect_id,
        "personas/personas.json",
        "persona-001",
        "messaging/email_templates.json",
        "email-001",
        "informs",
        data_dir=data_dir,
        created_by="message_crafter",
    )

    # Check outreach readiness
    readiness = get_stage_readiness(prospect_id, "outreach", data_dir=data_dir)
    assert readiness["ready"] is True


# --- Stage 5: Outreach ---


def test_outreach_stage(full_env):
    """Simulate outreach agent creating cadence from messaging."""
    data_dir = full_env["data_dir"]
    prospect_id = full_env["prospect_id"]
    prospect_dir = full_env["prospect_dir"]

    # Prep messaging data
    write_prospect_data(
        prospect_id,
        "messaging/email_templates.json",
        [
            {"id": "email-001", "type": "cold_outreach"},
        ],
        data_dir=data_dir,
    )
    write_prospect_data(
        prospect_id,
        "messaging/value_props.json",
        [
            {"persona_id": "persona-001"},
        ],
        data_dir=data_dir,
    )

    build_outreach_config(prospect_id, prospect_dir, data_dir=data_dir)
    get_outreach_tools()

    # Simulate cadence output
    cadence = {
        "prospect_id": "acme-corp",
        "cadence_name": "Acme Outreach",
        "steps": [
            {
                "step": 1,
                "day_offset": 0,
                "channel": "email",
                "template_id": "email-001",
                "status": "scheduled",
            },
            {"step": 2, "day_offset": 3, "channel": "linkedin", "status": "scheduled"},
        ],
    }
    write_prospect_data(
        prospect_id, "outreach/cadence.json", cadence, data_dir=data_dir
    )

    add_cross_reference(
        prospect_id,
        "messaging/email_templates.json",
        "email-001",
        "outreach/cadence.json",
        "step-1",
        "used_in",
        data_dir=data_dir,
        created_by="outreach_planner",
    )

    # Check pipeline readiness
    readiness = get_stage_readiness(prospect_id, "pipeline", data_dir=data_dir)
    assert readiness["ready"] is True


# --- Stage 6: Pipeline ---


def test_pipeline_stage(full_env):
    """Simulate pipeline agent managing deal and MEDDPICC."""
    data_dir = full_env["data_dir"]
    prospect_id = full_env["prospect_id"]
    prospect_dir = full_env["prospect_dir"]

    # Prep outreach data
    write_prospect_data(
        prospect_id, "outreach/cadence.json", {"steps": []}, data_dir=data_dir
    )

    build_pipeline_config(prospect_id, prospect_dir, data_dir=data_dir)
    tools = get_pipeline_tools()
    assert "create_deal" in tools

    # Create deal
    deal = create_deal(prospect_id, "Acme Enterprise License", data_dir=data_dir)
    assert deal["current_stage"] == "prospecting"

    # Advance stage
    deal = update_deal_stage(
        prospect_id, "discovery", "First meeting booked", data_dir=data_dir
    )
    assert deal["current_stage"] == "discovery"

    # Score MEDDPICC
    score_meddpicc(
        prospect_id, "identify_pain", 8, "Clear pain identified", data_dir=data_dir
    )
    score_meddpicc(prospect_id, "champion", 6, "Jane Smith engaged", data_dir=data_dir)
    sc = score_meddpicc(
        prospect_id, "economic_buyer", 4, "CTO identified", data_dir=data_dir
    )
    assert sc["total_score"] == 18

    # Detect risks
    risks = detect_risk_signals(prospect_id, data_dir=data_dir)
    assert "signals" in risks

    # Get summary
    summary = get_pipeline_summary(prospect_id, data_dir=data_dir)
    assert summary["deal"]["current_stage"] == "discovery"
    assert summary["meddpicc"]["total_score"] == 18

    # Cross-reference
    add_cross_reference(
        prospect_id,
        "outreach/cadence.json",
        "step-1",
        "pipeline/deal.json",
        "acme-corp",
        "triggers",
        data_dir=data_dir,
        created_by="pipeline_manager",
    )

    # Check follow-ups readiness
    readiness = get_stage_readiness(prospect_id, "follow_ups", data_dir=data_dir)
    assert readiness["ready"] is True


# --- Stage 7: Follow-ups ---


def test_followups_stage(full_env):
    """Simulate follow-up agent scheduling from pipeline data."""
    data_dir = full_env["data_dir"]
    prospect_id = full_env["prospect_id"]
    prospect_dir = full_env["prospect_dir"]

    # Prep pipeline data
    create_deal(prospect_id, "Acme Deal", data_dir=data_dir)

    build_followup_config(prospect_id, prospect_dir, data_dir=data_dir)
    tools = get_followup_tools()
    assert "schedule_followup" in tools

    # Schedule follow-ups
    fu1 = schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-12",
        "post_meeting",
        "email",
        "Send discovery call summary",
        data_dir=data_dir,
    )
    fu2 = schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-19",
        "proposal_check",
        "email",
        "Check on proposal review",
        data_dir=data_dir,
    )

    assert fu1["id"] == "fu-001"
    assert fu2["id"] == "fu-002"

    # Get pending
    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert len(pending) == 2

    # Complete one
    complete_followup(
        prospect_id, "fu-001", "Sent summary, positive response", data_dir=data_dir
    )
    pending = get_pending_followups(prospect_id, data_dir=data_dir)
    assert len(pending) == 1

    # Create trigger
    create_trigger(
        prospect_id,
        "risk_based",
        "Risk signals detected",
        "Alert sales manager",
        "email",
        data_dir=data_dir,
    )

    # Check triggers (should fire since detect_risk_signals creates signals)
    detect_risk_signals(prospect_id, data_dir=data_dir)
    fired = check_triggers(prospect_id, data_dir=data_dir)
    assert len(fired) >= 1

    # Cross-reference
    add_cross_reference(
        prospect_id,
        "pipeline/deal.json",
        "acme-corp",
        "follow_ups/scheduled.json",
        "fu-002",
        "triggers",
        data_dir=data_dir,
        created_by="followup_coordinator",
    )


# --- Full Cycle End-to-End ---


def test_full_cycle_end_to_end(full_env):
    """Complete workflow from prospect creation through all stages."""
    data_dir = full_env["data_dir"]
    prospect_id = full_env["prospect_id"]
    prospect_dir = full_env["prospect_dir"]
    orchestrator = full_env["orchestrator"]

    # 1. Research
    write_prospect_data(
        prospect_id, "research/company.json", {"name": "Acme Corp"}, data_dir=data_dir
    )
    write_prospect_data(
        prospect_id,
        "research/stakeholders.json",
        [{"id": "sth-001", "name": "Jane"}],
        data_dir=data_dir,
    )
    write_prospect_data(
        prospect_id,
        "research/pain_points.json",
        [{"id": "pp-001", "description": "Legacy"}],
        data_dir=data_dir,
    )
    orchestrator.update_after_stage(prospect_id, "research")

    # 2. Personas
    write_prospect_data(
        prospect_id,
        "personas/personas.json",
        [{"id": "persona-001", "name": "Jane"}],
        data_dir=data_dir,
    )
    write_prospect_data(
        prospect_id, "personas/meddpicc.json", {"overall_score": 22}, data_dir=data_dir
    )
    add_cross_reference(
        prospect_id,
        "research/pain_points.json",
        "pp-001",
        "personas/personas.json",
        "persona-001",
        "informs",
        data_dir=data_dir,
    )
    orchestrator.update_after_stage(prospect_id, "personas")

    # 3. Messaging
    write_prospect_data(
        prospect_id,
        "messaging/email_templates.json",
        [{"id": "email-001"}],
        data_dir=data_dir,
    )
    write_prospect_data(
        prospect_id,
        "messaging/value_props.json",
        [{"persona_id": "persona-001"}],
        data_dir=data_dir,
    )
    add_cross_reference(
        prospect_id,
        "personas/personas.json",
        "persona-001",
        "messaging/email_templates.json",
        "email-001",
        "informs",
        data_dir=data_dir,
    )
    orchestrator.update_after_stage(prospect_id, "messaging")

    # 4. Outreach
    write_prospect_data(
        prospect_id,
        "outreach/cadence.json",
        {"steps": [{"step": 1}]},
        data_dir=data_dir,
    )
    add_cross_reference(
        prospect_id,
        "messaging/email_templates.json",
        "email-001",
        "outreach/cadence.json",
        "step-1",
        "used_in",
        data_dir=data_dir,
    )
    orchestrator.update_after_stage(prospect_id, "outreach")

    # 5. Pipeline
    create_deal(prospect_id, "Acme Enterprise", data_dir=data_dir)
    update_deal_stage(prospect_id, "discovery", "Meeting scheduled", data_dir=data_dir)
    score_meddpicc(
        prospect_id, "identify_pain", 8, "Strong evidence", data_dir=data_dir
    )
    add_cross_reference(
        prospect_id,
        "outreach/cadence.json",
        "step-1",
        "pipeline/deal.json",
        "acme-corp",
        "triggers",
        data_dir=data_dir,
    )
    orchestrator.update_after_stage(prospect_id, "pipeline")

    # 6. Follow-ups
    schedule_followup(
        prospect_id,
        "persona-001",
        "2026-02-15",
        "post_meeting",
        "email",
        "Discovery follow-up",
        data_dir=data_dir,
    )
    create_trigger(
        prospect_id,
        "time_based",
        "No activity 7 days",
        "Send content",
        "email",
        data_dir=data_dir,
    )
    add_cross_reference(
        prospect_id,
        "pipeline/deal.json",
        "acme-corp",
        "follow_ups/scheduled.json",
        "fu-001",
        "triggers",
        data_dir=data_dir,
    )
    orchestrator.update_after_stage(prospect_id, "follow_ups")

    # Verify final manifest state
    manifest = full_env["manager"].get_prospect(prospect_id)
    assert set(manifest.stages_completed) == {
        "research",
        "personas",
        "messaging",
        "outreach",
        "pipeline",
        "follow_ups",
    }

    # Verify knowledge graph cross-references
    manifest_data = read_json(os.path.join(prospect_dir, "manifest.json"))
    xrefs = manifest_data["knowledge_graph"]["cross_references"]
    assert len(xrefs) == 5

    # Verify no more stages to suggest
    next_stage = orchestrator.suggest_next_stage(manifest.stages_completed)
    assert next_stage is None

    suggestions = orchestrator.suggest_next_steps(prospect_id)
    assert "All stages complete" in suggestions[0]


# --- Orchestrator routing ---


def test_orchestrator_routes_all_commands(full_env):
    """Verify the orchestrator routes all stage commands."""
    orchestrator = full_env["orchestrator"]

    for command in [
        "research",
        "personas",
        "messaging",
        "outreach",
        "pipeline",
        "follow-ups",
        "follow_ups",
        "followups",
    ]:
        route = orchestrator.route_command(command)
        assert route is not None, f"No route for command '{command}'"
        assert "agent" in route
        assert "stage" in route


def test_orchestrator_loads_prospect_context(full_env):
    """Verify prospect context loading includes expected keys."""
    orchestrator = full_env["orchestrator"]
    prospect_id = full_env["prospect_id"]

    context = orchestrator.load_prospect_context(prospect_id)
    assert context["prospect_id"] == "acme-corp"
    assert "manifest" in context
    assert "existing_files" in context
    assert "manifest.json" in context["existing_files"]


def test_orchestrator_resolve_prospect(full_env):
    orchestrator = full_env["orchestrator"]
    slug = orchestrator.resolve_prospect("Acme Corp")
    assert slug == "acme-corp"

    slug = orchestrator.resolve_prospect("Nonexistent Company")
    assert slug is None
