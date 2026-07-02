"""Compatibility helpers when Streamlit keeps stale sovereign_slm modules loaded."""

from __future__ import annotations

import inspect
from dataclasses import replace
from typing import Any, Callable

from sovereign_slm.decision_support import conservative_fallback
from sovereign_slm.inference import TriageResult
import sovereign_slm.inference as inference


def generate_triage_compat(
    model,
    tokenizer,
    scenario: str,
    **kwargs: Any,
) -> TriageResult:
    """Call generate_triage with only kwargs supported by the loaded implementation."""
    sig = inspect.signature(inference.generate_triage)
    supported = {key: value for key, value in kwargs.items() if key in sig.parameters}
    result = inference.generate_triage(model, tokenizer, scenario, **supported)

    wants_guards = kwargs.get("apply_guards", True)
    if wants_guards and "apply_guards" not in sig.parameters:
        if result.parsed is not None and result.adjusted is None:
            result = replace(result, adjusted=conservative_fallback(result.parsed))

    return result


def supports_kwarg(fn: Callable[..., Any], name: str) -> bool:
    return name in inspect.signature(fn).parameters
