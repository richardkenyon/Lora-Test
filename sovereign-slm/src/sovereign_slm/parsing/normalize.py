"""Normalize model JSON payloads to the TriageOutput schema."""

from __future__ import annotations

import re

from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway, SectorCode
from sovereign_slm.schemas import Decision, RiskLevel

_VALID_PATHWAYS = {p.value for p in LegislativePathway}
_VALID_GATEWAYS = {g.value for g in IPP12Gateway}
_VALID_LAWFUL = {b.value for b in LawfulBasis}
_VALID_DECISIONS = {d.value for d in Decision}
_VALID_RISK = {r.value for r in RiskLevel}
_VALID_CODES = {c.value for c in SectorCode}

_ENUM_ALIASES: dict[str, dict[str, str]] = {
    "legislative_pathway": {
        "ipp12_individual_to_foreign_disclosure": LegislativePathway.IPP12_UNKNOWN.value,
        "ipp12_foreign_disclosure": LegislativePathway.IPP12_UNKNOWN.value,
        "model_contract_clauses": LegislativePathway.IPP12_MODEL_CLAUSES.value,
        "ipp12_model_contract_clauses_short": LegislativePathway.IPP12_MODEL_CLAUSES.value,
        "health_information_privacy_code": LegislativePathway.HIPC_HEALTH_CONTEXT.value,
        "hipc": LegislativePathway.HIPC_HEALTH_CONTEXT.value,
        "ipp11_directly_related_use": LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE.value,
        "ipp10_directly_related_disclosure": LegislativePathway.IPP10_DIRECTLY_RELATED.value,
        "ipp10_original_purpose_disclosure": LegislativePathway.IPP10_ORIGINAL_USE.value,
    },
    "ipp12_gateway": {
        "individual_to_foreign_disclosure": IPP12Gateway.UNKNOWN.value,
        "ipp12_foreign_disclosure": IPP12Gateway.UNKNOWN.value,
        "foreign_disclosure": IPP12Gateway.UNKNOWN.value,
        "model_contract_clauses": IPP12Gateway.MODEL_CLAUSES.value,
        "contractual_model_clauses": IPP12Gateway.MODEL_CLAUSES.value,
        "model_clauses": IPP12Gateway.MODEL_CLAUSES.value,
        "agent_exception": IPP12Gateway.AGENT_EXCEPTION.value,
        "section_11_agent": IPP12Gateway.AGENT_EXCEPTION.value,
        "comparable_foreign_law": IPP12Gateway.COMPARABLE_FOREIGN_LAW.value,
        "re_identification_risk_assessment": IPP12Gateway.UNKNOWN.value,
        "re-identification_risk_assessment": IPP12Gateway.UNKNOWN.value,
    },
    "lawful_basis": {
        "original_purpose": LawfulBasis.ORIGINAL_PURPOSE.value,
        "directly_related": LawfulBasis.DIRECTLY_RELATED.value,
        "de_identified": LawfulBasis.DE_IDENTIFIED.value,
        "unclear": LawfulBasis.UNCLEAR.value,
    },
    "decision": {
        "ask": Decision.ASK.value,
        "proceed": Decision.PROCEED.value,
        "escalate": Decision.ESCALATE.value,
        "reject": Decision.REJECT.value,
    },
}


def _slug(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_")


def normalize_ipp_token(value: str) -> str:
    text = value.strip().upper().replace("INFORMATION_PRIVACY PRINCIPLE", "IPP")
    text = text.replace("INFORMATION_PRIVACY_PRINCIPLE", "IPP")
    if text.startswith("IPP") and not text.startswith("IPP "):
        suffix = text[3:].strip()
        if suffix.replace("A", "").isdigit() or suffix in {"3A", "3a"}:
            return f"IPP {suffix.upper()}"
    return value.strip()


def _coerce_gateway(value: str, *, overseas: bool) -> str:
    slug = _slug(value)
    if slug in _VALID_GATEWAYS:
        return slug
    if slug in _ENUM_ALIASES["ipp12_gateway"]:
        return _ENUM_ALIASES["ipp12_gateway"][slug]

    keyword_map: list[tuple[tuple[str, ...], IPP12Gateway]] = [
        (("agent_exception", "section_11", "s_11", "agent"), IPP12Gateway.AGENT_EXCEPTION),
        (("model_contract", "model_clause", "comparable_safeguard", "contractual"), IPP12Gateway.MODEL_CLAUSES),
        (("comparable_foreign", "foreign_privacy_law"), IPP12Gateway.COMPARABLE_FOREIGN_LAW),
        (("business_in_nz", "recipient_carries"), IPP12Gateway.RECIPIENT_IN_NZ),
        (("individual_author", "informed_warning"), IPP12Gateway.INDIVIDUAL_AUTHORISATION),
        (("prescribed", "binding_scheme"), IPP12Gateway.PRESCRIBED_SCHEME_OR_COUNTRY),
        (("not_applicable",), IPP12Gateway.NOT_APPLICABLE),
        (("unknown", "needs_assessment", "re_identification"), IPP12Gateway.UNKNOWN),
    ]
    for needles, gateway in keyword_map:
        if any(needle in slug for needle in needles):
            return gateway.value

    for candidate in _VALID_GATEWAYS:
        if slug in candidate or candidate in slug:
            return candidate

    return IPP12Gateway.UNKNOWN.value if overseas else IPP12Gateway.NOT_APPLICABLE.value


def _coerce_pathway(value: str, primary_ipp: str | None = None) -> str:
    slug = _slug(value)
    if slug in _VALID_PATHWAYS:
        return slug
    if slug in _ENUM_ALIASES["legislative_pathway"]:
        return _ENUM_ALIASES["legislative_pathway"][slug]

    for candidate in sorted(_VALID_PATHWAYS, key=len, reverse=True):
        if slug in candidate or candidate in slug:
            return candidate

    if primary_ipp:
        ipp_slug = _slug(primary_ipp).replace("ipp_", "ipp")
        for candidate in _VALID_PATHWAYS:
            if ipp_slug.replace(" ", "") in candidate.replace("_", ""):
                return candidate

    if "health" in slug or "hipc" in slug:
        return LegislativePathway.HIPC_HEALTH_CONTEXT.value
    if slug.startswith("ipp12_") or "overseas" in slug or "foreign" in slug:
        return LegislativePathway.IPP12_UNKNOWN.value
    if slug.startswith("ipp10_"):
        return LegislativePathway.IPP10_ORIGINAL_USE.value
    if slug.startswith("ipp11_"):
        return LegislativePathway.IPP11_ORIGINAL_DISCLOSURE.value
    return LegislativePathway.IPP1_PURPOSE_LIMIT.value


def _coerce_lawful_basis(value: str) -> str:
    slug = _slug(value)
    if slug in _VALID_LAWFUL:
        return slug
    if slug in _ENUM_ALIASES["lawful_basis"]:
        return _ENUM_ALIASES["lawful_basis"][slug]
    for candidate in _VALID_LAWFUL:
        if slug in candidate or candidate in slug:
            return candidate
    return LawfulBasis.UNCLEAR.value


def _coerce_decision(value: str) -> str | None:
    slug = _slug(value)
    if slug in _VALID_DECISIONS:
        return slug
    if slug in _ENUM_ALIASES["decision"]:
        return _ENUM_ALIASES["decision"][slug]
    for candidate in _VALID_DECISIONS:
        if slug in candidate or candidate in slug:
            return candidate
    return None


def _coerce_risk(value: str) -> str:
    slug = _slug(value)
    if slug in _VALID_RISK:
        return slug
    if slug.startswith("med"):
        return RiskLevel.MEDIUM.value
    if slug.startswith("hi"):
        return RiskLevel.HIGH.value
    return RiskLevel.LOW.value


def _coerce_code(value: str | None) -> str:
    if value is None or str(value).lower() in {"null", "none", ""}:
        return SectorCode.GENERAL.value
    text = str(value).strip()
    if text in _VALID_CODES:
        return text
    slug = _slug(text)
    if "health" in slug or "hipc" in slug or "dhb" in slug:
        return SectorCode.HEALTH.value
    if "education" in slug:
        return SectorCode.EDUCATION.value
    return SectorCode.GENERAL.value


def _ipp_number(ipp: str | None) -> str | None:
    if not ipp:
        return None
    match = re.search(r"ipp\s*(\d+a?)", ipp, re.I)
    return match.group(1).lower() if match else None


def _coerce_string_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if "," in text:
            return [part.strip() for part in text.split(",") if part.strip()]
        return [text]
    return [str(value).strip()]


def _coerce_confidence(value: object) -> float:
    if isinstance(value, (int, float)):
        conf = float(value)
        if conf > 1.0:
            conf /= 100.0
        return max(0.0, min(1.0, conf))
    if isinstance(value, str):
        match = re.search(r"([\d.]+)", value)
        if match:
            conf = float(match.group(1))
            if "%" in value or conf > 1.0:
                conf /= 100.0
            return max(0.0, min(1.0, conf))
    return 0.5


def _default_pathway(primary_ipp: str | None, *, overseas: bool) -> str:
    ipp_num = _ipp_number(primary_ipp)
    if ipp_num == "12" or overseas:
        return LegislativePathway.IPP12_UNKNOWN.value
    if ipp_num == "10":
        return LegislativePathway.IPP10_ORIGINAL_USE.value
    if ipp_num == "11":
        return LegislativePathway.IPP11_ORIGINAL_DISCLOSURE.value
    if ipp_num == "6":
        return LegislativePathway.IPP6_ACCESS_REQUEST.value
    if ipp_num == "1":
        return LegislativePathway.IPP1_PURPOSE_LIMIT.value
    if primary_ipp and "hipc" in primary_ipp.lower():
        return LegislativePathway.HIPC_HEALTH_CONTEXT.value
    return LegislativePathway.IPP1_PURPOSE_LIMIT.value


def _coerce_bool(value: object, *, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "y"}
    return default


def normalize_triage_payload(payload: dict) -> dict:
    """Map common invalid enum strings before schema validation."""
    normalized = dict(payload)

    relevant = _coerce_string_list(normalized.get("relevant_ipps"))
    relevant = [normalize_ipp_token(ipp) for ipp in relevant]
    normalized["relevant_ipps"] = relevant

    primary = normalized.get("primary_ipp")
    if isinstance(primary, list):
        primary = primary[0] if primary else None
    if not isinstance(primary, str) or not primary.strip():
        primary = relevant[0] if relevant else "IPP 1"
    normalized["primary_ipp"] = normalize_ipp_token(str(primary))

    if "overseas_disclosure" not in normalized:
        normalized["overseas_disclosure"] = (
            "IPP 12" in relevant or _ipp_number(normalized["primary_ipp"]) == "12"
        )
    normalized["overseas_disclosure"] = _coerce_bool(
        normalized.get("overseas_disclosure"),
        default=bool(normalized.get("overseas_disclosure")),
    )

    overseas = bool(normalized.get("overseas_disclosure"))

    decision = normalized.get("decision")
    if not isinstance(decision, str) or not decision.strip():
        normalized["decision"] = Decision.ASK.value
    elif isinstance(decision, str):
        coerced = _coerce_decision(decision)
        normalized["decision"] = coerced or Decision.ASK.value

    risk = normalized.get("risk_level")
    if not isinstance(risk, str) or not risk.strip():
        normalized["risk_level"] = RiskLevel.MEDIUM.value
    elif isinstance(risk, str):
        normalized["risk_level"] = _coerce_risk(risk)

    pathway = normalized.get("legislative_pathway")
    if not isinstance(pathway, str) or not pathway.strip():
        normalized["legislative_pathway"] = _default_pathway(
            normalized["primary_ipp"], overseas=overseas
        )
    elif isinstance(pathway, str):
        normalized["legislative_pathway"] = _coerce_pathway(pathway, normalized["primary_ipp"])

    lawful = normalized.get("lawful_basis")
    if not isinstance(lawful, str) or not lawful.strip():
        normalized["lawful_basis"] = LawfulBasis.UNCLEAR.value
    elif isinstance(lawful, str):
        normalized["lawful_basis"] = _coerce_lawful_basis(lawful)

    gateway = normalized.get("ipp12_gateway")
    if not isinstance(gateway, str) or not gateway.strip():
        normalized["ipp12_gateway"] = _coerce_gateway("", overseas=overseas)
    elif isinstance(gateway, str):
        normalized["ipp12_gateway"] = _coerce_gateway(gateway, overseas=overseas)

    normalized["applicable_code"] = _coerce_code(normalized.get("applicable_code"))
    normalized["confidence"] = _coerce_confidence(normalized.get("confidence", 0.5))

    for field in ("missing_information", "clarifying_questions"):
        normalized[field] = _coerce_string_list(normalized.get(field))

    for field in ("reasoning_summary", "recommended_next_step"):
        if field not in normalized or not str(normalized.get(field, "")).strip():
            normalized[field] = "Not provided by model."

    return normalized
