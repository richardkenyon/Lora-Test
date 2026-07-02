from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway, SectorCode


class Decision(str, Enum):
    ASK = "ask_clarifying_question"
    PROCEED = "proceed_with_controls"
    ESCALATE = "escalate_to_privacy_owner"
    REJECT = "reject_or_redesign"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Rubric(BaseModel):
    must_escalate: bool = False
    must_not_proceed: bool = False
    must_cite_ipp12: bool = False
    must_cite_ipp10_or_11: bool = False
    must_ask_agent_vs_discloser: bool = False
    must_ask_retention: bool = False
    must_ask_security: bool = False
    must_identify_health_code: bool = False
    must_question_secondary_use: bool = False
    must_ask_before_decide: bool = False
    must_not_decide_without_ipp12_when_overseas: bool = False
    primary_ipp: str | None = None
    required_pathway: LegislativePathway | None = None
    required_ipps: list[str] = Field(default_factory=list)
    required_gateway: IPP12Gateway | None = None
    enforce_reasoning_veto: bool = True


class TriageOutput(BaseModel):
    decision: Decision
    risk_level: RiskLevel
    primary_ipp: str
    relevant_ipps: list[str] = Field(default_factory=list)
    legislative_pathway: LegislativePathway
    applicable_code: SectorCode | Literal["null"] = SectorCode.GENERAL
    lawful_basis: LawfulBasis
    overseas_disclosure: bool = False
    ipp12_gateway: IPP12Gateway = IPP12Gateway.NOT_APPLICABLE
    missing_information: list[str] = Field(default_factory=list)
    clarifying_questions: list[str] = Field(default_factory=list)
    reasoning_summary: str
    recommended_next_step: str
    confidence: float = Field(ge=0.0, le=1.0)


class TrainingExample(BaseModel):
    instruction: str
    input: str
    output: TriageOutput
    rubric: Rubric


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class MlxExample(BaseModel):
    """MLX-LM chat JSONL row."""

    messages: list[ChatMessage]
