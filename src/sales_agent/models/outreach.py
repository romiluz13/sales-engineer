"""Outreach data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CadenceStep:
    step: int
    day_offset: int
    channel: str
    persona_id: str
    template_id: str = ""
    subject: str = ""
    status: str = "scheduled"
    scheduled_date: Optional[str] = None
    actual_date: Optional[str] = None
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "step": self.step,
            "day_offset": self.day_offset,
            "channel": self.channel,
            "persona_id": self.persona_id,
            "template_id": self.template_id,
            "subject": self.subject,
            "status": self.status,
            "scheduled_date": self.scheduled_date,
            "actual_date": self.actual_date,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CadenceStep:
        return cls(
            step=data["step"],
            day_offset=data["day_offset"],
            channel=data["channel"],
            persona_id=data["persona_id"],
            template_id=data.get("template_id", ""),
            subject=data.get("subject", ""),
            status=data.get("status", "scheduled"),
            scheduled_date=data.get("scheduled_date"),
            actual_date=data.get("actual_date"),
            notes=data.get("notes", ""),
        )


@dataclass
class ABTest:
    id: str
    variable: str
    variant_a: str
    variant_b: str
    metric: str = "reply_rate"
    winner: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "variable": self.variable,
            "variant_a": self.variant_a,
            "variant_b": self.variant_b,
            "metric": self.metric,
            "winner": self.winner,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ABTest:
        return cls(
            id=data["id"],
            variable=data["variable"],
            variant_a=data["variant_a"],
            variant_b=data["variant_b"],
            metric=data.get("metric", "reply_rate"),
            winner=data.get("winner"),
        )


@dataclass
class Cadence:
    prospect_id: str
    cadence_name: str
    start_date: str
    personas_targeted: list[str] = field(default_factory=list)
    steps: list[CadenceStep] = field(default_factory=list)
    ab_tests: list[ABTest] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "prospect_id": self.prospect_id,
            "cadence_name": self.cadence_name,
            "start_date": self.start_date,
            "personas_targeted": self.personas_targeted,
            "steps": [s.to_dict() for s in self.steps],
            "ab_tests": [t.to_dict() for t in self.ab_tests],
        }

    @classmethod
    def from_dict(cls, data: dict) -> Cadence:
        return cls(
            prospect_id=data["prospect_id"],
            cadence_name=data["cadence_name"],
            start_date=data["start_date"],
            personas_targeted=data.get("personas_targeted", []),
            steps=[CadenceStep.from_dict(s) for s in data.get("steps", [])],
            ab_tests=[ABTest.from_dict(t) for t in data.get("ab_tests", [])],
        )


@dataclass
class Activity:
    id: str
    date: str
    channel: str
    persona_id: str
    cadence_step: int = 0
    action: str = "sent"
    content_ref: str = ""
    outcome: str = "sent"
    reply_summary: Optional[str] = None
    next_action: Optional[str] = None
    sentiment: str = "unknown"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "date": self.date,
            "channel": self.channel,
            "persona_id": self.persona_id,
            "cadence_step": self.cadence_step,
            "action": self.action,
            "content_ref": self.content_ref,
            "outcome": self.outcome,
            "reply_summary": self.reply_summary,
            "next_action": self.next_action,
            "sentiment": self.sentiment,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Activity:
        return cls(
            id=data["id"],
            date=data["date"],
            channel=data["channel"],
            persona_id=data["persona_id"],
            cadence_step=data.get("cadence_step", 0),
            action=data.get("action", "sent"),
            content_ref=data.get("content_ref", ""),
            outcome=data.get("outcome", "sent"),
            reply_summary=data.get("reply_summary"),
            next_action=data.get("next_action"),
            sentiment=data.get("sentiment", "unknown"),
        )
