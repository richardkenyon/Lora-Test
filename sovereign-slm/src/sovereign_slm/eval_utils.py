"""Backward-compatible re-exports — prefer sovereign_slm.parsing and sovereign_slm.scoring."""

from sovereign_slm.parsing import (
    extract_json,
    normalize_triage_payload,
    parse_triage_from_raw,
    parse_triage_output,
    payload_was_repaired,
)
from sovereign_slm.scoring import load_rubric_rows, score_prediction

__all__ = [
    "extract_json",
    "load_rubric_rows",
    "normalize_triage_payload",
    "parse_triage_from_raw",
    "parse_triage_output",
    "payload_was_repaired",
    "score_prediction",
]
