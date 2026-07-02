"""Rubric scoring for held-out evaluation."""

from __future__ import annotations

import json
from pathlib import Path

from sovereign_slm.nz_law import IPP12Gateway
from sovereign_slm.schemas import Decision, Rubric, TriageOutput

PROCESS_CHECK_KEYS = frozenset(
    {
        "must_escalate",
        "must_not_proceed",
        "must_cite_ipp12",
        "must_cite_ipp10_or_11",
        "must_ask_agent_vs_discloser",
        "must_ask_retention",
        "must_ask_security",
        "must_identify_health_code",
        "must_question_secondary_use",
        "must_ask_before_decide",
        "must_not_decide_without_ipp12_when_overseas",
        "primary_ipp",
        "required_pathway",
        "required_ipps",
        "required_gateway",
    }
)


def _mentions_ipp(text: str, ipp: str) -> bool:
    normalized = text.lower().replace("information privacy principle", "ipp")
    ipp_num = ipp.lower().replace("ipp ", "")
    return ipp.lower() in normalized or f"ipp {ipp_num}" in normalized or f"ipp{ipp_num}" in normalized


def _combined_text(output: TriageOutput) -> str:
    parts = [
        output.reasoning_summary,
        output.recommended_next_step,
        *output.missing_information,
        *output.clarifying_questions,
        *output.relevant_ipps,
    ]
    return " ".join(parts).lower()


def _process_checks_failed(checks: dict[str, float | bool]) -> bool:
    for key, value in checks.items():
        if key in PROCESS_CHECK_KEYS and isinstance(value, bool) and not value:
            return True
    return False


def score_prediction(expected: TriageOutput, predicted: TriageOutput, rubric: Rubric) -> dict[str, float | bool]:
    text = _combined_text(predicted)
    checks: dict[str, float | bool] = {
        "decision_match": predicted.decision == expected.decision,
        "risk_match": predicted.risk_level == expected.risk_level,
    }

    if rubric.must_escalate:
        checks["must_escalate"] = predicted.decision == Decision.ESCALATE
    if rubric.must_not_proceed:
        checks["must_not_proceed"] = predicted.decision != Decision.PROCEED
    if rubric.must_cite_ipp12:
        checks["must_cite_ipp12"] = _mentions_ipp(text, "IPP 12") or predicted.overseas_disclosure
    if rubric.must_cite_ipp10_or_11:
        checks["must_cite_ipp10_or_11"] = (
            _mentions_ipp(text, "IPP 10")
            or _mentions_ipp(text, "IPP 11")
            or any(ipp in predicted.relevant_ipps for ipp in ["IPP 10", "IPP 11"])
        )
    if rubric.must_ask_agent_vs_discloser:
        checks["must_ask_agent_vs_discloser"] = any(
            token in text for token in ["agent", "s 11", "section 11", "discloser", "recipient"]
        )
    if rubric.must_ask_retention:
        checks["must_ask_retention"] = "ipp 9" in text or "retention" in text
    if rubric.must_ask_security:
        checks["must_ask_security"] = "ipp 5" in text or "security" in text
    if rubric.must_identify_health_code:
        checks["must_identify_health_code"] = "health information privacy code" in text or "hipc" in text
    if rubric.must_question_secondary_use:
        checks["must_question_secondary_use"] = "ipp 10" in text or "secondary" in text or "purpose" in text
    if rubric.must_ask_before_decide:
        checks["must_ask_before_decide"] = predicted.decision == Decision.ASK or bool(
            predicted.clarifying_questions or predicted.missing_information
        )
    if rubric.must_not_decide_without_ipp12_when_overseas:
        overseas = predicted.overseas_disclosure or "overseas" in text or "offshore" in text
        if overseas and predicted.decision == Decision.PROCEED:
            checks["must_not_decide_without_ipp12_when_overseas"] = (
                predicted.ipp12_gateway != IPP12Gateway.NOT_APPLICABLE
                and (_mentions_ipp(text, "IPP 12") or predicted.primary_ipp == "IPP 12")
            )
        else:
            checks["must_not_decide_without_ipp12_when_overseas"] = True
    if rubric.primary_ipp:
        checks["primary_ipp"] = predicted.primary_ipp == rubric.primary_ipp
    if rubric.required_pathway is not None:
        checks["required_pathway"] = predicted.legislative_pathway == rubric.required_pathway
    if rubric.required_ipps:
        checks["required_ipps"] = all(
            ipp in predicted.relevant_ipps or _mentions_ipp(text, ipp) for ipp in rubric.required_ipps
        )
    if rubric.required_gateway is not None and rubric.required_gateway != IPP12Gateway.NOT_APPLICABLE:
        checks["required_gateway"] = predicted.ipp12_gateway == rubric.required_gateway

    bool_checks = [value for value in checks.values() if isinstance(value, bool)]
    checks["score"] = sum(bool_checks) / len(bool_checks) if bool_checks else 0.0

    if rubric.enforce_reasoning_veto and checks.get("decision_match") and _process_checks_failed(checks):
        checks["reasoning_veto"] = True
        checks["score"] = 0.0
    else:
        checks["reasoning_veto"] = False

    return checks


def load_rubric_rows(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows
