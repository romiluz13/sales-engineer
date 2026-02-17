"""Messaging data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SupportingPoint:
    point: str
    evidence: str = ""
    pain_ref: str = ""

    def to_dict(self) -> dict:
        return {
            "point": self.point,
            "evidence": self.evidence,
            "pain_ref": self.pain_ref,
        }

    @classmethod
    def from_dict(cls, data: dict) -> SupportingPoint:
        return cls(
            point=data["point"],
            evidence=data.get("evidence", ""),
            pain_ref=data.get("pain_ref", ""),
        )


@dataclass
class ValueProp:
    persona_id: str
    primary_value_prop: str
    supporting_points: list[SupportingPoint] = field(default_factory=list)
    roi_statement: str = ""
    differentiator: str = ""

    def to_dict(self) -> dict:
        return {
            "persona_id": self.persona_id,
            "primary_value_prop": self.primary_value_prop,
            "supporting_points": [sp.to_dict() for sp in self.supporting_points],
            "roi_statement": self.roi_statement,
            "differentiator": self.differentiator,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ValueProp:
        return cls(
            persona_id=data["persona_id"],
            primary_value_prop=data["primary_value_prop"],
            supporting_points=[
                SupportingPoint.from_dict(sp)
                for sp in data.get("supporting_points", [])
            ],
            roi_statement=data.get("roi_statement", ""),
            differentiator=data.get("differentiator", ""),
        )


@dataclass
class EmailTemplate:
    id: str
    persona_id: str
    sequence_position: int
    type: str
    subject_line: str
    body: str
    subject_line_alt: Optional[str] = None
    framework: str = "PAS"
    call_to_action: str = ""
    personalization_tokens: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "persona_id": self.persona_id,
            "sequence_position": self.sequence_position,
            "type": self.type,
            "subject_line": self.subject_line,
            "subject_line_alt": self.subject_line_alt,
            "body": self.body,
            "framework": self.framework,
            "call_to_action": self.call_to_action,
            "personalization_tokens": self.personalization_tokens,
        }

    @classmethod
    def from_dict(cls, data: dict) -> EmailTemplate:
        return cls(
            id=data["id"],
            persona_id=data["persona_id"],
            sequence_position=data["sequence_position"],
            type=data["type"],
            subject_line=data["subject_line"],
            body=data["body"],
            subject_line_alt=data.get("subject_line_alt"),
            framework=data.get("framework", "PAS"),
            call_to_action=data.get("call_to_action", ""),
            personalization_tokens=data.get("personalization_tokens", []),
        )


@dataclass
class CallScript:
    id: str
    persona_id: str
    opening: str = ""
    situation_questions: list[str] = field(default_factory=list)
    problem_questions: list[str] = field(default_factory=list)
    implication_questions: list[str] = field(default_factory=list)
    need_payoff_questions: list[str] = field(default_factory=list)
    closing: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "persona_id": self.persona_id,
            "opening": self.opening,
            "situation_questions": self.situation_questions,
            "problem_questions": self.problem_questions,
            "implication_questions": self.implication_questions,
            "need_payoff_questions": self.need_payoff_questions,
            "closing": self.closing,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CallScript:
        return cls(
            id=data["id"],
            persona_id=data["persona_id"],
            opening=data.get("opening", ""),
            situation_questions=data.get("situation_questions", []),
            problem_questions=data.get("problem_questions", []),
            implication_questions=data.get("implication_questions", []),
            need_payoff_questions=data.get("need_payoff_questions", []),
            closing=data.get("closing", ""),
        )


@dataclass
class ObjectionHandler:
    persona_id: str
    objection: str
    category: str
    response_framework: str = "feel-felt-found"
    response: str = ""
    proof_point: str = ""
    follow_up_question: str = ""

    def to_dict(self) -> dict:
        return {
            "persona_id": self.persona_id,
            "objection": self.objection,
            "category": self.category,
            "response_framework": self.response_framework,
            "response": self.response,
            "proof_point": self.proof_point,
            "follow_up_question": self.follow_up_question,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ObjectionHandler:
        return cls(
            persona_id=data["persona_id"],
            objection=data["objection"],
            category=data["category"],
            response_framework=data.get("response_framework", "feel-felt-found"),
            response=data.get("response", ""),
            proof_point=data.get("proof_point", ""),
            follow_up_question=data.get("follow_up_question", ""),
        )
