"""Knowledge graph data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CrossReference:
    id: str
    from_file: str
    from_id: str
    to_file: str
    to_id: str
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
            id=data["id"],
            from_file=data["from_file"],
            from_id=data["from_id"],
            to_file=data["to_file"],
            to_id=data["to_id"],
            relationship=data.get("relationship", "informs"),
            created_at=data.get("created_at"),
            created_by=data.get("created_by"),
        )


@dataclass
class StageReadiness:
    target_stage: str
    ready: bool = False
    prerequisites: dict[str, bool] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "target_stage": self.target_stage,
            "ready": self.ready,
            "prerequisites": self.prerequisites,
            "missing": self.missing,
        }

    @classmethod
    def from_dict(cls, data: dict) -> StageReadiness:
        return cls(
            target_stage=data["target_stage"],
            ready=data.get("ready", False),
            prerequisites=data.get("prerequisites", {}),
            missing=data.get("missing", []),
        )
