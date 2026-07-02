"""Parse raw model output into validated TriageOutput."""

from __future__ import annotations

import logging

from sovereign_slm.parsing.extract import extract_json
from sovereign_slm.parsing.normalize import normalize_triage_payload
from sovereign_slm.schemas import TriageOutput

logger = logging.getLogger(__name__)

__all__ = [
    "extract_json",
    "normalize_triage_payload",
    "parse_triage_from_raw",
    "parse_triage_output",
    "payload_was_repaired",
]


def parse_triage_output(payload: dict | None) -> TriageOutput | None:
    if payload is None:
        return None
    try:
        return TriageOutput.model_validate(normalize_triage_payload(payload))
    except Exception as exc:
        logger.debug("Triage parse failed: %s", exc)
        return None


def parse_triage_from_raw(raw: str) -> tuple[TriageOutput | None, dict | None]:
    """Extract + normalize + validate from raw model text."""
    payload = extract_json(raw)
    if payload is None:
        return None, None
    normalized = normalize_triage_payload(payload)
    return parse_triage_output(payload), normalized


def payload_was_repaired(raw_payload: dict, normalized: dict) -> bool:
    """True when we had to infer or coerce fields to satisfy the schema."""
    for key in (
        "decision",
        "risk_level",
        "primary_ipp",
        "legislative_pathway",
        "lawful_basis",
        "ipp12_gateway",
        "applicable_code",
        "confidence",
    ):
        if key not in raw_payload or raw_payload.get(key) in (None, "", []):
            return True
    return raw_payload != normalized
