"""Runtime compatibility when older inference modules are still loaded."""

from __future__ import annotations

from pathlib import Path

import sovereign_slm.inference as inference
from sovereign_slm.inference import TriageResult
from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway
from sovereign_slm.runtime_compat import generate_triage_compat
from sovereign_slm.schemas import Decision, RiskLevel, TriageOutput


def _sample_output(*, confidence: float = 0.2) -> TriageOutput:
    return TriageOutput(
        decision=Decision.ESCALATE,
        risk_level=RiskLevel.HIGH,
        primary_ipp="IPP 12",
        relevant_ipps=["IPP 12"],
        legislative_pathway=LegislativePathway.IPP12_UNKNOWN,
        lawful_basis=LawfulBasis.UNCLEAR,
        reasoning_summary="test",
        recommended_next_step="test",
        confidence=confidence,
        ipp12_gateway=IPP12Gateway.UNKNOWN,
        overseas_disclosure=True,
    )


def test_generate_triage_compat_drops_unsupported_kwargs(monkeypatch):
    parsed = _sample_output(confidence=0.2)
    captured: dict[str, object] = {}

    def legacy_generate(model, tokenizer, scenario, *, max_tokens=512, use_rag=False, repo_root=None):
        captured["model"] = model
        captured["kwargs"] = {
            "max_tokens": max_tokens,
            "use_rag": use_rag,
            "repo_root": repo_root,
        }
        return TriageResult(raw="{}", parsed=parsed, adjusted=None)

    monkeypatch.setattr(inference, "generate_triage", legacy_generate)

    result = generate_triage_compat(
        object(),
        object(),
        "share data overseas",
        use_rag=True,
        repo_root=Path("."),
        apply_guards=True,
        rag_top_k=4,
    )

    assert "apply_guards" not in captured["kwargs"]
    assert "rag_top_k" not in captured["kwargs"]
    assert result.adjusted is not None
    assert result.adjusted.decision == Decision.ESCALATE
