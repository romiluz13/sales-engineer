"""Prospect manifest data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from sales_agent.utils.timestamps import now_iso


@dataclass
class PrimaryContact:
    name: str
    title: str
    email: str

    def to_dict(self) -> dict:
        return {"name": self.name, "title": self.title, "email": self.email}

    @classmethod
    def from_dict(cls, data: dict) -> PrimaryContact:
        return cls(name=data["name"], title=data["title"], email=data["email"])


@dataclass
class CrossReference:
    id: str = ""
    from_file: str = ""
    from_id: str = ""
    to_file: str = ""
    to_id: str = ""
    relationship: str = "informs"
    created_at: Optional[str] = None
    created_by: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "from_file": self.from_file,
            "from_id": self.from_id,
            "to_file": self.to_file,
            "to_id": self.to_id,
            "relationship": self.relationship,
            "created_at": self.created_at,
            "created_by": self.created_by,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CrossReference:
        return cls(
            id=data.get("id", ""),
            from_file=data.get("from_file", ""),
            from_id=data.get("from_id", ""),
            to_file=data.get("to_file", ""),
            to_id=data.get("to_id", ""),
            relationship=data.get("relationship", "informs"),
            created_at=data.get("created_at"),
            created_by=data.get("created_by"),
        )


@dataclass
class KnowledgeGraphState:
    research_ready: bool = False
    personas_ready: bool = False
    messaging_ready: bool = False
    outreach_active: bool = False
    pipeline_active: bool = False
    follow_ups_active: bool = False
    last_activity: Optional[str] = None
    cross_references: list[CrossReference] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "research_ready": self.research_ready,
            "personas_ready": self.personas_ready,
            "messaging_ready": self.messaging_ready,
            "outreach_active": self.outreach_active,
            "pipeline_active": self.pipeline_active,
            "follow_ups_active": self.follow_ups_active,
            "last_activity": self.last_activity,
            "cross_references": [cr.to_dict() for cr in self.cross_references],
        }

    @classmethod
    def from_dict(cls, data: dict) -> KnowledgeGraphState:
        return cls(
            research_ready=data.get("research_ready", False),
            personas_ready=data.get("personas_ready", False),
            messaging_ready=data.get("messaging_ready", False),
            outreach_active=data.get("outreach_active", False),
            pipeline_active=data.get("pipeline_active", False),
            follow_ups_active=data.get("follow_ups_active", False),
            last_activity=data.get("last_activity"),
            cross_references=[
                CrossReference.from_dict(cr) for cr in data.get("cross_references", [])
            ],
        )


@dataclass
class ProspectManifest:
    id: str
    company_name: str
    website: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    current_stage: str = "research"
    stages_completed: list[str] = field(default_factory=list)
    deal_value: Optional[float] = None
    priority: str = "medium"
    tags: list[str] = field(default_factory=list)
    primary_contact: Optional[PrimaryContact] = None
    knowledge_graph: KnowledgeGraphState = field(default_factory=KnowledgeGraphState)

    def __post_init__(self):
        ts = now_iso()
        if self.created_at is None:
            self.created_at = ts
        if self.updated_at is None:
            self.updated_at = ts

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "company_name": self.company_name,
            "website": self.website,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "current_stage": self.current_stage,
            "stages_completed": self.stages_completed,
            "deal_value": self.deal_value,
            "priority": self.priority,
            "tags": self.tags,
            "primary_contact": (
                self.primary_contact.to_dict() if self.primary_contact else None
            ),
            "knowledge_graph": self.knowledge_graph.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> ProspectManifest:
        contact = None
        if data.get("primary_contact"):
            contact = PrimaryContact.from_dict(data["primary_contact"])
        kg = KnowledgeGraphState()
        if data.get("knowledge_graph"):
            kg = KnowledgeGraphState.from_dict(data["knowledge_graph"])
        return cls(
            id=data["id"],
            company_name=data["company_name"],
            website=data.get("website"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            current_stage=data.get("current_stage", "research"),
            stages_completed=data.get("stages_completed", []),
            deal_value=data.get("deal_value"),
            priority=data.get("priority", "medium"),
            tags=data.get("tags", []),
            primary_contact=contact,
            knowledge_graph=kg,
        )
