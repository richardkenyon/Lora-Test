"""Pipeline visualisation — instrumented triage (MLX loaded on demand)."""

from __future__ import annotations

from pathlib import Path

from sovereign_slm.decision_support import classify_confidence
from sovereign_slm.demo_viz import (
    TraceStep,
    TriageTrace,
    engine_architecture_html,
    live_pipeline_html,
    trace_timeline_height,
    trace_timeline_html,
)
from sovereign_slm.inference import build_system_prompt
from sovereign_slm.legal.rag import detect_ipp_hints
from sovereign_slm.runtime_compat import generate_triage_compat

__all__ = [
    "TraceStep",
    "TriageTrace",
    "engine_architecture_html",
    "live_pipeline_html",
    "trace_timeline_height",
    "trace_timeline_html",
    "run_instrumented_triage",
]


def run_instrumented_triage(
    model,
    tokenizer,
    scenario: str,
    *,
    repo_root: Path,
    use_rag: bool = True,
    rag_top_k: int = 4,
    max_tokens: int = 768,
) -> TriageTrace:
    """Run triage via shared inference path and build demo trace steps."""
    ipp_hints = detect_ipp_hints(scenario)
    steps: list[TraceStep] = [
        TraceStep(
            "scenario",
            "Scenario ingested",
            f"{len(scenario.split())} words · privacy use/disclosure proposal",
            {"preview": scenario[:200] + ("…" if len(scenario) > 200 else "")},
        ),
        TraceStep(
            "hints",
            "IPP hints detected",
            ", ".join(ipp_hints) if ipp_hints else "General triage (no strong keyword match)",
            {"ipp_hints": ipp_hints},
        ),
    ]

    result = generate_triage_compat(
        model,
        tokenizer,
        scenario,
        max_tokens=max_tokens,
        use_rag=use_rag,
        repo_root=repo_root,
        rag_top_k=rag_top_k,
        apply_guards=True,
    )

    if use_rag:
        steps.append(
            TraceStep(
                "rag",
                "Legal RAG retrieval",
                f"{len(result.citations)} chunks from corpus.jsonl",
                {"citations": result.citations},
            )
        )
    else:
        steps.append(
            TraceStep("rag", "Legal RAG skipped", "Adapter-only mode — no statute injection", {}),
        )

    system = build_system_prompt(legal_context=result.legal_context or None)
    steps.append(
        TraceStep(
            "prompt",
            "Prompt assembled",
            f"System prompt ~{len(system):,} chars · JSON schema enforced",
            {"system_chars": len(system)},
        )
    )
    steps.append(
        TraceStep(
            "infer",
            "MLX inference complete",
            "Qwen3-1.7B-4bit + active LoRA adapter on Apple Silicon",
            {"raw_chars": len(result.raw)},
        )
    )

    parsed = result.parsed
    adjusted = result.adjusted
    if adjusted is not None:
        guard_note = ""
        if parsed is not None and adjusted.decision != parsed.decision:
            guard_note = f" · guard: {parsed.decision.value} → {adjusted.decision.value}"
        conf = classify_confidence(adjusted.confidence)
        steps.append(
            TraceStep(
                "parse",
                "Parse & confidence guard",
                f"decision={adjusted.decision.value} · {conf.value}{guard_note}",
                {"parsed": adjusted.model_dump()},
            )
        )
    else:
        steps.append(
            TraceStep(
                "parse",
                "Parse failed",
                "Model output was not valid triage JSON — check raw output",
                {},
            )
        )

    steps.append(
        TraceStep(
            "officer",
            "Awaiting officer",
            "assist_not_replace — confirm, reject, correct, or OOD",
            {},
        )
    )

    legal_preview = result.legal_context[:500] + ("…" if len(result.legal_context) > 500 else "")

    return TriageTrace(
        result_raw=result.raw,
        parsed=parsed,
        citations=result.citations,
        legal_context_preview=legal_preview,
        ipp_hints=result.ipp_hints or ipp_hints,
        steps=steps,
        adjusted=adjusted,
        schema_repaired=result.schema_repaired,
    )
