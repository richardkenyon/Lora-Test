"""Shared rubric evaluation loop for scripts/evaluate.py and flywheel promotion."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_slm.decision_support import conservative_fallback
from sovereign_slm.scoring import load_rubric_rows, score_prediction
from sovereign_slm.inference import generate_triage, load_model
from sovereign_slm.schemas import Rubric, TriageOutput


def run_rubric_eval(
    repo_root: Path,
    adapter_path: Path | None,
    rubrics_path: Path,
    *,
    model: str,
    max_samples: int,
    max_tokens: int = 512,
    use_rag: bool = False,
    rag_top_k: int = 5,
    apply_guards: bool = True,
    temperature: float = 0.0,
) -> dict[str, Any]:
    rows = load_rubric_rows(rubrics_path)
    if max_samples > 0:
        rows = rows[:max_samples]
    if not rows:
        return {"average_score": 0.0, "samples": 0, "decision_match_rate": 0.0}

    model_obj, tokenizer = load_model(model, adapter_path)
    scores: list[float] = []
    decision_matches = 0

    for row in rows:
        result = generate_triage(
            model_obj,
            tokenizer,
            row["input"],
            max_tokens=max_tokens,
            temperature=temperature,
            use_rag=use_rag,
            repo_root=repo_root,
            rag_top_k=rag_top_k,
            apply_guards=apply_guards,
        )
        predicted = result.adjusted or result.parsed
        expected = TriageOutput.model_validate(row["expected"])
        rubric = Rubric.model_validate(row["rubric"])
        if predicted is None:
            scores.append(0.0)
            continue
        scored = score_prediction(expected, predicted, rubric)
        scores.append(float(scored["score"]))
        if predicted.decision == expected.decision:
            decision_matches += 1

    avg = sum(scores) / len(scores)
    return {
        "average_score": avg,
        "samples": len(scores),
        "decision_match_rate": decision_matches / len(scores),
    }
