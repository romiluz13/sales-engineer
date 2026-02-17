"""Follow-up data models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class FollowUp:
    id: str
    prospect_id: str
    persona_id: str
    due_date: str
    type: str
    channel: str = "email"
    priority: str = "medium"
    context: str = ""
    suggested_content: str = ""
    template_ref: Optional[str] = None
    status: str = "pending"
    created_by: str = "system"
    trigger_ref: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "prospect_id": self.prospect_id,
            "persona_id": self.persona_id,
            "due_date": self.due_date,
            "type": self.type,
            "channel": self.channel,
            "priority": self.priority,
            "context": self.context,
            "suggested_content": self.suggested_content,
            "template_ref": self.template_ref,
            "status": self.status,
            "created_by": self.created_by,
            "trigger_ref": self.trigger_ref,
        }

    @classmethod
    def from_dict(cls, data: dict) -> FollowUp:
        return cls(
            id=data["id"],
            prospect_id=data["prospect_id"],
            persona_id=data["persona_id"],
            due_date=data["due_date"],
            type=data["type"],
            channel=data.get("channel", "email"),
            priority=data.get("priority", "medium"),
            context=data.get("context", ""),
            suggested_content=data.get("suggested_content", ""),
            template_ref=data.get("template_ref"),
            status=data.get("status", "pending"),
            created_by=data.get("created_by", "system"),
            trigger_ref=data.get("trigger_ref"),
        )


@dataclass
class Trigger:
    id: str
    prospect_id: str
    type: str
    condition: str
    action: str
    channel: str = "email"
    active: bool = True
    last_checked: Optional[str] = None
    fired_count: int = 0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "prospect_id": self.prospect_id,
            "type": self.type,
            "condition": self.condition,
            "action": self.action,
            "channel": self.channel,
            "active": self.active,
            "last_checked": self.last_checked,
            "fired_count": self.fired_count,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Trigger:
        return cls(
            id=data["id"],
            prospect_id=data["prospect_id"],
            type=data["type"],
            condition=data["condition"],
            action=data["action"],
            channel=data.get("channel", "email"),
            active=data.get("active", True),
            last_checked=data.get("last_checked"),
            fired_count=data.get("fired_count", 0),
        )


@dataclass
class CompletedFollowUp:
    id: str
    prospect_id: str
    persona_id: str
    completed_date: str
    type: str
    channel: str = "email"
    outcome: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "prospect_id": self.prospect_id,
            "persona_id": self.persona_id,
            "completed_date": self.completed_date,
            "type": self.type,
            "channel": self.channel,
            "outcome": self.outcome,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CompletedFollowUp:
        return cls(
            id=data["id"],
            prospect_id=data["prospect_id"],
            persona_id=data["persona_id"],
            completed_date=data["completed_date"],
            type=data["type"],
            channel=data.get("channel", "email"),
            outcome=data.get("outcome", ""),
        )
