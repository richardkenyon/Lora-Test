"""Human + machine decision support patterns (adapted from SunPork / Horizon work).

Source: sunpork-feed-predictor/domains/sunpork/docs/human-decision-producer-journey.md
        docs/horizon-farms-modelling-research-foundation.md (MREQ contracts)
"""

from __future__ import annotations

from enum import Enum

from sovereign_slm.schemas import Decision, TriageOutput

RECOMMENDATION_POSTURE = "assist_not_replace"

JOURNEY_STEPS: tuple[str, ...] = (
    "Know the case — tacit agency context (purpose, systems, prior advice) is real data.",
    "Intake rhythm — slot triage into existing privacy review / legal escalation workflow.",
    "Signals arrive — IPP mapping, pathway, IPP 12 gateway, risk band (with legal RAG when enabled).",
    "Blend & confirm — privacy officer confirms or overrides; disagreement is logged for the flywheel.",
    "Institutional habit — approved patterns become standard pack; model improves from logged corrections.",
)

PRODUCT_RULES: tuple[str, ...] = (
    "Assist, not replace — never auto-approve a use or disclosure.",
    "Confidence visible — surface confidence, missing_information, and clarifying_questions.",
    "Inspection before automation — high risk and IPP 12 unknown → escalate_to_privacy_owner.",
    "Officer override — reject/correct in serve.py and Streamlit demo; overrides feed continuous learning.",
    "Pilot before scale — promote flywheel candidates only when eval gates pass.",
    "Ground in primary law when RAG enabled — cite retrieved statute/OPC text, do not invent sections.",
)

# Horizon MREQ-style thresholds (adapted)
CONFIDENCE_HIGH = 0.80
CONFIDENCE_LOW = 0.65


class ConfidenceClass(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class OverrideReason(str, Enum):
    """Why a human overrode the model (SunPork/Horizon override logging pattern)."""

    TACIT_CONTEXT = "tacit_agency_context"
    MISSING_FACTS = "missing_facts_on_ground"
    LEGAL_COMPLEXITY = "legal_complexity_beyond_triage"
    WRONG_REASONING = "model_wrong_reasoning"
    WRONG_DECISION = "model_wrong_decision"
    OUT_OF_DISTRIBUTION = "out_of_distribution_scenario"
    OTHER = "other"


def classify_confidence(score: float) -> ConfidenceClass:
    if score >= CONFIDENCE_HIGH:
        return ConfidenceClass.HIGH
    if score >= CONFIDENCE_LOW:
        return ConfidenceClass.MEDIUM
    return ConfidenceClass.LOW


def conservative_fallback(output: TriageOutput) -> TriageOutput:
    """Downgrade over-confident proceed paths when confidence is low (MREQ-04 analogue)."""
    if output.confidence >= CONFIDENCE_LOW:
        return output
    if output.decision == Decision.PROCEED:
        return output.model_copy(
            update={
                "decision": Decision.ASK,
                "recommended_next_step": (
                    "Low model confidence — obtain missing facts and privacy officer review "
                    "before proceeding."
                ),
            }
        )
    if output.risk_level.value == "high" and output.decision != Decision.ESCALATE:
        return output.model_copy(
            update={
                "decision": Decision.ESCALATE,
                "recommended_next_step": "Escalate to privacy owner — high risk with low confidence.",
            }
        )
    return output


def posture_banner() -> str:
    return (
        f"Posture: {RECOMMENDATION_POSTURE.replace('_', ' ')} — "
        "model supplies IPP analysis; privacy officer owns the decision."
    )
