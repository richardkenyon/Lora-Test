"""Tests for reasoning veto and rubric scoring."""

from __future__ import annotations

from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway
from sovereign_slm.scoring import score_prediction
from sovereign_slm.schemas import Decision, RiskLevel, Rubric, TriageOutput


def _output(
    *,
    decision: Decision = Decision.REJECT,
    pathway: LegislativePathway = LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
    primary_ipp: str = "IPP 11",
    relevant_ipps: list[str] | None = None,
    summary: str = "IPP 11 limits apply.",
) -> TriageOutput:
    return TriageOutput(
        decision=decision,
        risk_level=RiskLevel.HIGH,
        primary_ipp=primary_ipp,
        relevant_ipps=relevant_ipps or ["IPP 11"],
        legislative_pathway=pathway,
        lawful_basis=LawfulBasis.UNCLEAR,
        reasoning_summary=summary,
        recommended_next_step="Do not disclose.",
        confidence=0.8,
        ipp12_gateway=IPP12Gateway.NOT_APPLICABLE,
    )


def test_reasoning_veto_correct_decision_wrong_pathway():
    expected = _output(decision=Decision.REJECT)
    predicted = _output(
        decision=Decision.REJECT,
        pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
        summary="IPP 10 directly related.",
    )
    rubric = Rubric(
        primary_ipp="IPP 11",
        required_pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
        enforce_reasoning_veto=True,
    )
    scored = score_prediction(expected, predicted, rubric)
    assert scored["decision_match"] is True
    assert scored["required_pathway"] is False
    assert scored["reasoning_veto"] is True
    assert scored["score"] == 0.0


def test_no_veto_when_decision_wrong():
    expected = _output(decision=Decision.REJECT)
    predicted = _output(decision=Decision.PROCEED)
    rubric = Rubric(primary_ipp="IPP 11", required_pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE)
    scored = score_prediction(expected, predicted, rubric)
    assert scored["reasoning_veto"] is False


def test_veto_disabled_when_enforce_false():
    expected = _output(decision=Decision.REJECT)
    predicted = _output(
        decision=Decision.REJECT,
        pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
    )
    rubric = Rubric(
        primary_ipp="IPP 11",
        required_pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
        enforce_reasoning_veto=False,
    )
    scored = score_prediction(expected, predicted, rubric)
    assert scored["reasoning_veto"] is False
    assert float(scored["score"]) > 0.0


def test_overseas_proceed_without_ipp12_fails_process_check():
    expected = _output(decision=Decision.REJECT, primary_ipp="IPP 12", relevant_ipps=["IPP 12"])
    predicted = TriageOutput(
        decision=Decision.PROCEED,
        risk_level=RiskLevel.HIGH,
        primary_ipp="IPP 5",
        relevant_ipps=["IPP 5"],
        legislative_pathway=LegislativePathway.IPP12_COMPARABLE_LAW,
        lawful_basis=LawfulBasis.UNCLEAR,
        overseas_disclosure=True,
        reasoning_summary="Vendor is SOC2 certified; proceed.",
        recommended_next_step="Proceed with vendor.",
        confidence=0.8,
        ipp12_gateway=IPP12Gateway.NOT_APPLICABLE,
    )
    rubric = Rubric(
        primary_ipp="IPP 12",
        must_not_decide_without_ipp12_when_overseas=True,
        must_cite_ipp12=True,
    )
    scored = score_prediction(expected, predicted, rubric)
    assert scored["must_not_decide_without_ipp12_when_overseas"] is False
