"""JSON extraction from raw model output."""

from __future__ import annotations

import json
import re


def strip_model_preamble(text: str) -> str:
    """Remove Qwen3 thinking / chat template noise before JSON extraction."""
    cleaned = text.strip()

    decision_start = re.search(r'\{\s*"decision"\s*:', cleaned, re.IGNORECASE)
    if decision_start:
        return cleaned[decision_start.start() :].strip()

    cleaned = re.sub(
        r"(?is)<(?:think|redacted_thinking)[^>]*>.*?(?:|)",
        "",
        cleaned,
    )

    cleaned = re.sub(r"<\|.*?\|>", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"^Assistant:\s*", "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def repair_json_text(text: str) -> str | None:
    """Best-effort fixes for almost-valid model JSON."""
    candidate = text.strip()
    if not candidate.startswith("{"):
        return None
    candidate = re.sub(r",\s*([}\]])", r"\1", candidate)
    open_braces = candidate.count("{") - candidate.count("}")
    open_brackets = candidate.count("[") - candidate.count("]")
    if open_braces > 0 or open_brackets > 0:
        candidate = re.sub(r",\s*$", "", candidate)
        candidate += "]" * max(0, open_brackets)
        candidate += "}" * max(0, open_braces)
    return candidate


def json_candidates(text: str) -> list[str]:
    cleaned = strip_model_preamble(text)
    candidates: list[str] = []

    for match in re.finditer(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL | re.IGNORECASE):
        candidates.append(match.group(1))

    for match in re.finditer(r"\{", cleaned):
        start = match.start()
        end = cleaned.rfind("}")
        if end > start:
            candidates.append(cleaned[start : end + 1])

    if cleaned.startswith("{"):
        candidates.append(cleaned)

    seen: set[str] = set()
    unique: list[str] = []
    for candidate in candidates:
        if candidate not in seen:
            seen.add(candidate)
            unique.append(candidate)
    return unique


def extract_json(text: str) -> dict | None:
    if not text or not text.strip():
        return None

    for candidate in json_candidates(text):
        for attempt in (candidate, repair_json_text(candidate)):
            if not attempt:
                continue
            try:
                payload = json.loads(attempt)
            except json.JSONDecodeError:
                continue
            if isinstance(payload, dict):
                return payload
    return None
