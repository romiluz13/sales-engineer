"""Research data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CompanyIntel:
    name: str
    website: Optional[str] = None
    founding_year: Optional[int] = None
    headquarters: Optional[str] = None
    employee_count: Optional[int] = None
    revenue_range: Optional[str] = None
    growth_stage: Optional[str] = None
    products: list[str] = field(default_factory=list)
    tech_stack: list[str] = field(default_factory=list)
    recent_news: list[str] = field(default_factory=list)
    mission: Optional[str] = None
    source_urls: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "website": self.website,
            "founding_year": self.founding_year,
            "headquarters": self.headquarters,
            "employee_count": self.employee_count,
            "revenue_range": self.revenue_range,
            "growth_stage": self.growth_stage,
            "products": self.products,
            "tech_stack": self.tech_stack,
            "recent_news": self.recent_news,
            "mission": self.mission,
            "source_urls": self.source_urls,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CompanyIntel:
        return cls(
            name=data["name"],
            website=data.get("website"),
            founding_year=data.get("founding_year"),
            headquarters=data.get("headquarters"),
            employee_count=data.get("employee_count"),
            revenue_range=data.get("revenue_range"),
            growth_stage=data.get("growth_stage"),
            products=data.get("products", []),
            tech_stack=data.get("tech_stack", []),
            recent_news=data.get("recent_news", []),
            mission=data.get("mission"),
            source_urls=data.get("source_urls", []),
        )


@dataclass
class IndustryContext:
    vertical: str
    sub_vertical: Optional[str] = None
    trends: list[str] = field(default_factory=list)
    challenges: list[str] = field(default_factory=list)
    competitors: list[dict] = field(default_factory=list)
    market_position: Optional[str] = None
    differentiators: list[str] = field(default_factory=list)
    regulatory_factors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "vertical": self.vertical,
            "sub_vertical": self.sub_vertical,
            "trends": self.trends,
            "challenges": self.challenges,
            "competitors": self.competitors,
            "market_position": self.market_position,
            "differentiators": self.differentiators,
            "regulatory_factors": self.regulatory_factors,
        }

    @classmethod
    def from_dict(cls, data: dict) -> IndustryContext:
        return cls(
            vertical=data["vertical"],
            sub_vertical=data.get("sub_vertical"),
            trends=data.get("trends", []),
            challenges=data.get("challenges", []),
            competitors=data.get("competitors", []),
            market_position=data.get("market_position"),
            differentiators=data.get("differentiators", []),
            regulatory_factors=data.get("regulatory_factors", []),
        )


@dataclass
class Stakeholder:
    id: str
    name: str
    title: str
    linkedin_url: Optional[str] = None
    role_in_buying: Optional[str] = None
    department: Optional[str] = None
    seniority: Optional[str] = None
    source: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "title": self.title,
            "linkedin_url": self.linkedin_url,
            "role_in_buying": self.role_in_buying,
            "department": self.department,
            "seniority": self.seniority,
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Stakeholder:
        return cls(
            id=data["id"],
            name=data["name"],
            title=data["title"],
            linkedin_url=data.get("linkedin_url"),
            role_in_buying=data.get("role_in_buying"),
            department=data.get("department"),
            seniority=data.get("seniority"),
            source=data.get("source"),
        )


@dataclass
class PainPoint:
    id: str
    category: str
    description: str
    evidence_source: Optional[str] = None
    confidence: str = "medium"
    relevance_to_product: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category": self.category,
            "description": self.description,
            "evidence_source": self.evidence_source,
            "confidence": self.confidence,
            "relevance_to_product": self.relevance_to_product,
        }

    @classmethod
    def from_dict(cls, data: dict) -> PainPoint:
        return cls(
            id=data["id"],
            category=data["category"],
            description=data["description"],
            evidence_source=data.get("evidence_source"),
            confidence=data.get("confidence", "medium"),
            relevance_to_product=data.get("relevance_to_product"),
        )
