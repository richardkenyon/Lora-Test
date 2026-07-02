"""Frontier-model rubric eval (same prompts + scoring as local MLX path)."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from sovereign_slm.decision_support import conservative_fallback
from sovereign_slm.frontier_client import FrontierClient, FrontierClientError
from sovereign_slm.frontier_config import FrontierSettings
from sovereign_slm.inference import build_system_prompt
from sovereign_slm.legal.rag import retrieve_for_scenario
from sovereign_slm.parsing import parse_triage_from_raw
from sovereign_slm.scoring import load_rubric_rows, score_prediction
from sovereign_slm.schemas import Rubric, TriageOutput


def generate_triage_frontier(
    client: FrontierClient,
    scenario: str,
    *,
    repo_root: Path,
    use_rag: bool = True,
    rag_top_k: int = 5,
    apply_guards: bool = True,
    model: str | None = None,
) -> dict[str, Any]:
    legal_context = ""
    if use_rag:
        chunks, legal_context = retrieve_for_scenario(scenario, repo_root=repo_root, top_k=rag_top_k)
        if not chunks:
            legal_context = "No legal corpus loaded. Run: python scripts/fetch_legal_corpus.py"

    system = build_system_prompt(legal_context=legal_context or None)
    started = time.perf_counter()
    raw = client.chat(system, scenario, json_mode=True, model=model)
    latency_ms = (time.perf_counter() - started) * 1000

    parsed, _normalized = parse_triage_from_raw(raw)
    adjusted = conservative_fallback(parsed) if parsed is not None and apply_guards else parsed
    return {
        "raw": raw,
        "parsed": parsed,
        "adjusted": adjusted,
        "latency_ms": latency_ms,
    }


def run_frontier_rubric_eval(
    repo_root: Path,
    rubrics_path: Path,
    *,
    max_samples: int = 0,
    use_rag: bool = True,
    rag_top_k: int = 5,
    apply_guards: bool = True,
    model: str | None = None,
    settings: FrontierSettings | None = None,
) -> dict[str, Any]:
    rows = load_rubric_rows(rubrics_path)
    if max_samples > 0:
        rows = rows[:max_samples]
    if not rows:
        return {"average_score": 0.0, "samples": 0, "decision_match_rate": 0.0}

    settings = settings or FrontierSettings.from_env(repo_root)
    if not settings.is_configured:
        raise FrontierClientError("Frontier LLM not configured — reuse cyber-agent .env (see docs/frontier-baseline.md)")

    scores: list[float] = []
    decision_matches = 0
    latencies: list[float] = []
    per_case: list[dict[str, Any]] = []
    provider = settings.provider
    model_label = model or settings.model

    with FrontierClient(settings) as client:
        for row in rows:
            result = generate_triage_frontier(
                client,
                row["input"],
                repo_root=repo_root,
                use_rag=use_rag,
                rag_top_k=rag_top_k,
                apply_guards=apply_guards,
                model=model,
            )
            latencies.append(float(result["latency_ms"]))
            predicted = result["adjusted"] or result["parsed"]
            expected = TriageOutput.model_validate(row["expected"])
            rubric = Rubric.model_validate(row["rubric"])
            case_id = row.get("case_id", "?")
            if predicted is None:
                scores.append(0.0)
                per_case.append(
                    {
                        "case_id": case_id,
                        "predicted": None,
                        "expected": expected.decision.value,
                        "score": 0.0,
                    }
                )
                continue
            scored = score_prediction(expected, predicted, rubric)
            score = float(scored["score"])
            scores.append(score)
            if predicted.decision == expected.decision:
                decision_matches += 1
            per_case.append(
                {
                    "case_id": case_id,
                    "predicted": predicted.decision.value,
                    "expected": expected.decision.value,
                    "score": score,
                }
            )

    n = len(rows)
    return {
        "average_score": sum(scores) / n if scores else 0.0,
        "samples": n,
        "decision_match_rate": decision_matches / n if n else 0.0,
        "latency_ms_avg": sum(latencies) / len(latencies) if latencies else 0.0,
        "provider": provider,
        "model": model_label,
        "rag": use_rag,
        "eval_backend": "frontier",
        "per_case": per_case,
    }
