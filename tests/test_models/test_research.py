"""Tests for research data models."""

from sales_agent.models.research import (
    CompanyIntel,
    IndustryContext,
    Stakeholder,
    PainPoint,
)


def test_company_intel_minimal():
    ci = CompanyIntel(name="Acme Corp")
    assert ci.name == "Acme Corp"
    assert ci.website is None
    assert ci.employee_count is None


def test_company_intel_roundtrip():
    ci = CompanyIntel(
        name="Acme Corp",
        website="https://acme.com",
        founding_year=2010,
        headquarters="San Francisco, CA",
        employee_count=500,
        revenue_range="$50M-$100M",
        growth_stage="scaleup",
        products=["Cloud Infra", "DevOps Tools"],
        tech_stack=["Python", "Kubernetes"],
        recent_news=["Series C funding"],
        mission="Simplify cloud infrastructure",
        source_urls=["https://acme.com/about"],
    )
    d = ci.to_dict()
    restored = CompanyIntel.from_dict(d)
    assert restored.name == "Acme Corp"
    assert restored.employee_count == 500
    assert restored.products == ["Cloud Infra", "DevOps Tools"]


def test_industry_context_roundtrip():
    ic = IndustryContext(
        vertical="Cloud Infrastructure",
        sub_vertical="DevOps",
        trends=["GitOps adoption", "Platform engineering"],
        challenges=["Complexity", "Cost management"],
        competitors=[{"name": "Rival Inc", "positioning": "Enterprise-focused"}],
        market_position="Challenger",
        differentiators=["Developer experience", "Speed"],
        regulatory_factors=["SOC2", "GDPR"],
    )
    d = ic.to_dict()
    restored = IndustryContext.from_dict(d)
    assert restored.vertical == "Cloud Infrastructure"
    assert len(restored.competitors) == 1


def test_stakeholder_roundtrip():
    s = Stakeholder(
        id="stk-001",
        name="Jane Smith",
        title="VP Engineering",
        linkedin_url="https://linkedin.com/in/janesmith",
        role_in_buying="champion",
        department="Engineering",
        seniority="VP",
        source="Company website",
    )
    d = s.to_dict()
    restored = Stakeholder.from_dict(d)
    assert restored.id == "stk-001"
    assert restored.name == "Jane Smith"
    assert restored.role_in_buying == "champion"


def test_pain_point_roundtrip():
    pp = PainPoint(
        id="pp-001",
        category="technology",
        description="Legacy deployment pipeline causing 2-hour release cycles",
        evidence_source="Job posting for DevOps Engineer",
        confidence="high",
        relevance_to_product="Direct - our tool reduces deployment time by 80%",
    )
    d = pp.to_dict()
    restored = PainPoint.from_dict(d)
    assert restored.id == "pp-001"
    assert restored.category == "technology"
    assert restored.confidence == "high"
