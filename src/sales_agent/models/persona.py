"""Persona and stakeholder data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CommunicationPreferences:
    channel: str = "email"
    style: str = "data-driven"
    best_time: str = "morning"

    def to_dict(self) -> dict:
        return {
            "channel": self.channel,
            "style": self.style,
            "best_time": self.best_time,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CommunicationPreferences:
        return cls(
            channel=data.get("channel", "email"),
            style=data.get("style", "data-driven"),
            best_time=data.get("best_time", "morning"),
        )


@dataclass
class Objection:
    objection: str
    category: str

    def to_dict(self) -> dict:
        return {"objection": self.objection, "category": self.category}

    @classmethod
    def from_dict(cls, data: dict) -> Objection:
        return cls(objection=data["objection"], category=data["category"])


@dataclass
class Persona:
    id: str
    name: str
    title: str
    department: Optional[str] = None
    seniority: Optional[str] = None
    buying_role: str = "end_user"
    influence_level: str = "medium"
    communication_preferences: Optional[CommunicationPreferences] = None
    pain_points: list[str] = field(default_factory=list)
    goals: list[str] = field(default_factory=list)
    kpis: list[str] = field(default_factory=list)
    likely_objections: list[Objection] = field(default_factory=list)
    messaging_angle: Optional[str] = None
    engagement_priority: int = 1
    notes: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "title": self.title,
            "department": self.department,
            "seniority": self.seniority,
            "buying_role": self.buying_role,
            "influence_level": self.influence_level,
            "communication_preferences": (
                self.communication_preferences.to_dict()
                if self.communication_preferences
                else None
            ),
            "pain_points": self.pain_points,
            "goals": self.goals,
            "kpis": self.kpis,
            "likely_objections": [o.to_dict() for o in self.likely_objections],
            "messaging_angle": self.messaging_angle,
            "engagement_priority": self.engagement_priority,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Persona:
        comm = None
        if data.get("communication_preferences"):
            comm = CommunicationPreferences.from_dict(data["communication_preferences"])
        return cls(
            id=data["id"],
            name=data["name"],
            title=data["title"],
            department=data.get("department"),
            seniority=data.get("seniority"),
            buying_role=data.get("buying_role", "end_user"),
            influence_level=data.get("influence_level", "medium"),
            communication_preferences=comm,
            pain_points=data.get("pain_points", []),
            goals=data.get("goals", []),
            kpis=data.get("kpis", []),
            likely_objections=[
                Objection.from_dict(o) for o in data.get("likely_objections", [])
            ],
            messaging_angle=data.get("messaging_angle"),
            engagement_priority=data.get("engagement_priority", 1),
            notes=data.get("notes"),
        )


@dataclass
class StakeholderMap:
    entries: list[dict] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"entries": self.entries, "gaps": self.gaps}

    @classmethod
    def from_dict(cls, data: dict) -> StakeholderMap:
        return cls(entries=data.get("entries", []), gaps=data.get("gaps", []))


@dataclass
class MeddpiccDimension:
    score: int = 0
    evidence: str = ""
    gaps: str = ""

    def to_dict(self) -> dict:
        return {"score": self.score, "evidence": self.evidence, "gaps": self.gaps}

    @classmethod
    def from_dict(cls, data: dict) -> MeddpiccDimension:
        return cls(
            score=data.get("score", 0),
            evidence=data.get("evidence", ""),
            gaps=data.get("gaps", ""),
        )


@dataclass
class MeddpiccQualification:
    metrics: MeddpiccDimension = field(default_factory=MeddpiccDimension)
    economic_buyer: MeddpiccDimension = field(default_factory=MeddpiccDimension)
    decision_criteria: MeddpiccDimension = field(default_factory=MeddpiccDimension)
    decision_process: MeddpiccDimension = field(default_factory=MeddpiccDimension)
    identify_pain: MeddpiccDimension = field(default_factory=MeddpiccDimension)
    champion: MeddpiccDimension = field(default_factory=MeddpiccDimension)
    competition: MeddpiccDimension = field(default_factory=MeddpiccDimension)
    overall_score: int = 0
    qualification_status: str = "insufficient_data"
    recommended_actions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "metrics": self.metrics.to_dict(),
            "economic_buyer": self.economic_buyer.to_dict(),
            "decision_criteria": self.decision_criteria.to_dict(),
            "decision_process": self.decision_process.to_dict(),
            "identify_pain": self.identify_pain.to_dict(),
            "champion": self.champion.to_dict(),
            "competition": self.competition.to_dict(),
            "overall_score": self.overall_score,
            "qualification_status": self.qualification_status,
            "recommended_actions": self.recommended_actions,
        }

    @classmethod
    def from_dict(cls, data: dict) -> MeddpiccQualification:
        dims = [
            "metrics",
            "economic_buyer",
            "decision_criteria",
            "decision_process",
            "identify_pain",
            "champion",
            "competition",
        ]
        kwargs = {}
        for dim in dims:
            if dim in data:
                kwargs[dim] = MeddpiccDimension.from_dict(data[dim])
        kwargs["overall_score"] = data.get("overall_score", 0)
        kwargs["qualification_status"] = data.get(
            "qualification_status", "insufficient_data"
        )
        kwargs["recommended_actions"] = data.get("recommended_actions", [])
        return cls(**kwargs)
