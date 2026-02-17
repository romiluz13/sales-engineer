"""Pipeline data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from sales_agent.utils.timestamps import now_iso


DEAL_STAGES = [
    "prospecting",
    "discovery",
    "demo",
    "proposal",
    "negotiation",
    "closed_won",
    "closed_lost",
]


@dataclass
class Deal:
    prospect_id: str
    deal_name: str
    current_stage: str = "prospecting"
    stages: list[str] = field(default_factory=lambda: list(DEAL_STAGES))
    deal_value_arr: Optional[float] = None
    close_probability: int = 20
    expected_close_date: Optional[str] = None
    days_in_current_stage: int = 0
    stage_entered_date: Optional[str] = None
    next_step: Optional[str] = None
    next_step_date: Optional[str] = None
    owner: str = "User"
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def __post_init__(self):
        ts = now_iso()
        if self.created_at is None:
            self.created_at = ts
        if self.updated_at is None:
            self.updated_at = ts
        if self.stage_entered_date is None:
            self.stage_entered_date = ts[:10]

    def to_dict(self) -> dict:
        return {
            "prospect_id": self.prospect_id,
            "deal_name": self.deal_name,
            "current_stage": self.current_stage,
            "stages": self.stages,
            "deal_value_arr": self.deal_value_arr,
            "close_probability": self.close_probability,
            "expected_close_date": self.expected_close_date,
            "days_in_current_stage": self.days_in_current_stage,
            "stage_entered_date": self.stage_entered_date,
            "next_step": self.next_step,
            "next_step_date": self.next_step_date,
            "owner": self.owner,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Deal:
        return cls(
            prospect_id=data["prospect_id"],
            deal_name=data["deal_name"],
            current_stage=data.get("current_stage", "prospecting"),
            stages=data.get("stages", list(DEAL_STAGES)),
            deal_value_arr=data.get("deal_value_arr"),
            close_probability=data.get("close_probability", 20),
            expected_close_date=data.get("expected_close_date"),
            days_in_current_stage=data.get("days_in_current_stage", 0),
            stage_entered_date=data.get("stage_entered_date"),
            next_step=data.get("next_step"),
            next_step_date=data.get("next_step_date"),
            owner=data.get("owner", "User"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )


@dataclass
class MeddpiccScoreItem:
    score: int = 0
    max_score: int = 10
    evidence: str = ""
    action_needed: str = ""

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "max": self.max_score,
            "evidence": self.evidence,
            "action_needed": self.action_needed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> MeddpiccScoreItem:
        return cls(
            score=data.get("score", 0),
            max_score=data.get("max", 10),
            evidence=data.get("evidence", ""),
            action_needed=data.get("action_needed", ""),
        )


@dataclass
class MeddpiccScore:
    prospect_id: str
    scores: dict[str, MeddpiccScoreItem] = field(default_factory=dict)
    total_score: int = 0
    max_score: int = 70
    percentage: int = 0
    qualification: str = "insufficient_data"
    top_3_actions: list[str] = field(default_factory=list)
    scored_at: Optional[str] = None

    def __post_init__(self):
        if self.scored_at is None:
            self.scored_at = now_iso()

    def to_dict(self) -> dict:
        return {
            "prospect_id": self.prospect_id,
            "scored_at": self.scored_at,
            "scores": {k: v.to_dict() for k, v in self.scores.items()},
            "total_score": self.total_score,
            "max_score": self.max_score,
            "percentage": self.percentage,
            "qualification": self.qualification,
            "top_3_actions": self.top_3_actions,
        }

    @classmethod
    def from_dict(cls, data: dict) -> MeddpiccScore:
        scores = {}
        for k, v in data.get("scores", {}).items():
            scores[k] = MeddpiccScoreItem.from_dict(v)
        return cls(
            prospect_id=data["prospect_id"],
            scores=scores,
            total_score=data.get("total_score", 0),
            max_score=data.get("max_score", 70),
            percentage=data.get("percentage", 0),
            qualification=data.get("qualification", "insufficient_data"),
            top_3_actions=data.get("top_3_actions", []),
            scored_at=data.get("scored_at"),
        )


@dataclass
class RiskSignal:
    id: str
    detected_at: str
    type: str
    severity: str
    description: str
    evidence: str = ""
    recommended_action: str = ""
    resolved: bool = False

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "detected_at": self.detected_at,
            "type": self.type,
            "severity": self.severity,
            "description": self.description,
            "evidence": self.evidence,
            "recommended_action": self.recommended_action,
            "resolved": self.resolved,
        }

    @classmethod
    def from_dict(cls, data: dict) -> RiskSignal:
        return cls(
            id=data["id"],
            detected_at=data["detected_at"],
            type=data["type"],
            severity=data["severity"],
            description=data["description"],
            evidence=data.get("evidence", ""),
            recommended_action=data.get("recommended_action", ""),
            resolved=data.get("resolved", False),
        )


@dataclass
class StageTransition:
    from_stage: str
    to_stage: str
    timestamp: str
    reason: str = ""
    evidence: str = ""

    def to_dict(self) -> dict:
        return {
            "from_stage": self.from_stage,
            "to_stage": self.to_stage,
            "timestamp": self.timestamp,
            "reason": self.reason,
            "evidence": self.evidence,
        }

    @classmethod
    def from_dict(cls, data: dict) -> StageTransition:
        return cls(
            from_stage=data["from_stage"],
            to_stage=data["to_stage"],
            timestamp=data["timestamp"],
            reason=data.get("reason", ""),
            evidence=data.get("evidence", ""),
        )
