"""pass@k and worst-of-k reliability evaluation (Tacit-style release science)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_slm.inference import generate_triage, load_model
from sovereign_slm.scoring import load_rubric_rows, score_prediction
from sovereign_slm.schemas import Rubric, TriageOutput


def _score_draw(
    model_obj: Any,
    tokenizer: Any,
    row: dict[str, Any],
    *,
    repo_root: Path,
    temperature: float,
    use_rag: bool,
    rag_top_k: int,
    apply_guards: bool,
) -> float:
    result = generate_triage(
        model_obj,
        tokenizer,
        row["input"],
        temperature=temperature,
        use_rag=use_rag,
        repo_root=repo_root,
        rag_top_k=rag_top_k,
        apply_guards=apply_guards,
    )
    predicted = result.adjusted or result.parsed
    if predicted is None:
        return 0.0
    expected = TriageOutput.model_validate(row["expected"])
    rubric = Rubric.model_validate(row["rubric"])
    scored = score_prediction(expected, predicted, rubric)
    return float(scored["score"])


def run_reliability_eval(
    repo_root: Path,
    adapter_path: Path | None,
    rubrics_path: Path,
    *,
    model: str,
    max_samples: int = 10,
    k: int = 4,
    temperature: float = 0.7,
    pass_threshold: float = 0.90,
    use_rag: bool = True,
    rag_top_k: int = 5,
    apply_guards: bool = False,
) -> dict[str, Any]:
    """Multi-sample eval: pass@1 (greedy), pass@k rate, worst-of-k average."""
    rows = load_rubric_rows(rubrics_path)
    if max_samples > 0:
        rows = rows[:max_samples]
    if not rows:
        return {
            "pass_at_1_avg": 0.0,
            "pass_at_k_rate": 0.0,
            "worst_of_k_avg": 0.0,
            "worst_case_avg": 0.0,
            "samples": 0,
            "k": k,
            "pass_threshold": pass_threshold,
        }

    model_obj, tokenizer = load_model(model, adapter_path)

    pass_at_1_scores: list[float] = []
    pass_at_k_hits = 0
    worst_of_k_scores: list[float] = []

    for row in rows:
        greedy = _score_draw(
            model_obj,
            tokenizer,
            row,
            repo_root=repo_root,
            temperature=0.0,
            use_rag=use_rag,
            rag_top_k=rag_top_k,
            apply_guards=apply_guards,
        )
        pass_at_1_scores.append(greedy)

        draw_scores: list[float] = []
        for _ in range(k):
            draw_scores.append(
                _score_draw(
                    model_obj,
                    tokenizer,
                    row,
                    repo_root=repo_root,
                    temperature=temperature,
                    use_rag=use_rag,
                    rag_top_k=rag_top_k,
                    apply_guards=apply_guards,
                )
            )
        if any(score >= pass_threshold for score in draw_scores):
            pass_at_k_hits += 1
        worst_of_k_scores.append(min(draw_scores) if draw_scores else 0.0)

    n = len(rows)
    worst_avg = sum(worst_of_k_scores) / n
    return {
        "pass_at_1_avg": sum(pass_at_1_scores) / n,
        "pass_at_k_rate": pass_at_k_hits / n,
        "worst_of_k_avg": worst_avg,
        "worst_case_avg": worst_avg,
        "samples": n,
        "k": k,
        "temperature": temperature,
        "pass_threshold": pass_threshold,
    }
