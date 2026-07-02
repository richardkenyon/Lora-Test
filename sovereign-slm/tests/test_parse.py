"""Unit tests for triage JSON parsing and normalization."""

from __future__ import annotations

from sovereign_slm.parsing import (
    extract_json,
    normalize_triage_payload,
    parse_triage_output,
)
from sovereign_slm.nz_law import IPP12Gateway, LegislativePathway, LawfulBasis
from sovereign_slm.schemas import Decision, RiskLevel, TriageOutput


def _minimal_payload(**overrides) -> dict:
    base = {
        "decision": Decision.ASK.value,
        "risk_level": RiskLevel.MEDIUM.value,
        "primary_ipp": "IPP 12",
        "relevant_ipps": ["IPP 12"],
        "legislative_pathway": LegislativePathway.IPP12_UNKNOWN.value,
        "applicable_code": "Privacy Act 2020",
        "lawful_basis": LawfulBasis.UNCLEAR.value,
        "overseas_disclosure": True,
        "ipp12_gateway": IPP12Gateway.UNKNOWN.value,
        "missing_information": [],
        "clarifying_questions": [],
        "reasoning_summary": "test",
        "recommended_next_step": "test",
        "confidence": 0.8,
    }
    base.update(overrides)
    return base


def test_extract_json_strips_thinking_block():
    raw = """<think>
reasoning here
</think>

{"decision": "ask_clarifying_question", "risk_level": "medium", "primary_ipp": "IPP 12",
 "relevant_ipps": ["IPP 12"], "legislative_pathway": "ipp12_unknown_needs_assessment",
 "applicable_code": "Privacy Act 2020", "lawful_basis": "lawful_basis_unclear",
 "overseas_disclosure": true, "ipp12_gateway": "unknown_needs_assessment",
 "missing_information": [], "clarifying_questions": [],
 "reasoning_summary": "x", "recommended_next_step": "y", "confidence": 0.7}"""
    payload = extract_json(raw)
    assert payload is not None
    assert payload["decision"] == "ask_clarifying_question"


def test_normalize_gateway_alias():
    out = parse_triage_output(
        _minimal_payload(ipp12_gateway="re-identification_risk_assessment")
    )
    assert out is not None
    assert out.ipp12_gateway == IPP12Gateway.UNKNOWN


def test_normalize_model_contract_clauses():
    out = parse_triage_output(_minimal_payload(ipp12_gateway="model_contract_clauses"))
    assert out is not None
    assert out.ipp12_gateway == IPP12Gateway.MODEL_CLAUSES


def test_overseas_not_inferred_from_reasoning_text():
    """Regression: 'no overseas issues' in reasoning must not flip overseas_disclosure."""
    payload = _minimal_payload(
        overseas_disclosure=None,
        relevant_ipps=["IPP 10"],
        primary_ipp="IPP 10",
        reasoning_summary="No overseas issues identified for this domestic use.",
    )
    del payload["overseas_disclosure"]
    normalized = normalize_triage_payload(payload)
    assert normalized["overseas_disclosure"] is False


def test_overseas_inferred_from_ipp12_in_relevant():
    payload = _minimal_payload(overseas_disclosure=None, relevant_ipps=["IPP 11", "IPP 12"])
    del payload["overseas_disclosure"]
    normalized = normalize_triage_payload(payload)
    assert normalized["overseas_disclosure"] is True


def test_fill_missing_required_fields():
    out = parse_triage_output({"decision": "escalate", "primary_ipp": "IPP12", "risk_level": "high"})
    assert out is not None
    assert out.decision == Decision.ESCALATE
    assert out.primary_ipp == "IPP 12"
    assert out.legislative_pathway == LegislativePathway.IPP12_UNKNOWN


def test_coerce_comma_separated_ipps():
    out = parse_triage_output(
        _minimal_payload(relevant_ipps="IPP 11, IPP 12", primary_ipp="IPP 12")
    )
    assert out is not None
    assert "IPP 11" in out.relevant_ipps
    assert "IPP 12" in out.relevant_ipps


def test_confidence_percent_string():
    out = parse_triage_output(_minimal_payload(confidence="82%"))
    assert out is not None
    assert abs(out.confidence - 0.82) < 0.01
