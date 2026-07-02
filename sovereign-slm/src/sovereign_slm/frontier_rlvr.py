"""Frontier teacher RLVR — collect high-reward completions for local SFT."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sovereign_slm.frontier_client import FrontierClient, FrontierClientError
from sovereign_slm.frontier_config import FrontierSettings
from sovereign_slm.frontier_eval import generate_triage_frontier
from sovereign_slm.reward import rubric_reward
from sovereign_slm.rlvr import SampleResult, summarize_collection, write_rlvr_training_queue
from sovereign_slm.scoring import load_rubric_rows
from sovereign_slm.schemas import Rubric, TriageOutput


@dataclass
class FrontierCollectResult:
    input: str
    expected: TriageOutput
    rubric: Rubric
    predicted: TriageOutput | None
    raw: str
    reward: float
    source: str  # frontier | gold_fallback
    latency_ms: float


def collect_frontier_teacher(
    repo_root: Path,
    rubrics_path: Path,
    *,
    max_samples: int = 0,
    min_reward: float = 0.85,
    use_rag: bool = True,
    rag_top_k: int = 5,
    model: str | None = None,
    settings: FrontierSettings | None = None,
    gold_fallback: bool = False,
    generate_fn: Callable[..., dict[str, Any]] | None = None,
) -> list[FrontierCollectResult]:
    """Run frontier model on rubric rows; keep high-reward predictions for SFT."""
    rows = load_rubric_rows(rubrics_path)
    if max_samples > 0:
        rows = rows[:max_samples]
    if not rows:
        return []

    settings = settings or FrontierSettings.from_env(repo_root)
    if not settings.is_configured:
        raise FrontierClientError("Frontier not configured — see docs/frontier-baseline.md")

    results: list[FrontierCollectResult] = []

    gen_fn = generate_fn or generate_triage_frontier

    with FrontierClient(settings) as client:
        for row in rows:
            expected = TriageOutput.model_validate(row["expected"])
            rubric = Rubric.model_validate(row["rubric"])
            gen = gen_fn(
                client,
                row["input"],
                repo_root=repo_root,
                use_rag=use_rag,
                rag_top_k=rag_top_k,
                apply_guards=False,
                model=model,
            )
            predicted = gen["adjusted"] or gen["parsed"]
            raw = gen["raw"]
            latency = float(gen["latency_ms"])
            reward = 0.0 if predicted is None else rubric_reward(expected, predicted, rubric)

            if predicted is not None and reward >= min_reward:
                results.append(
                    FrontierCollectResult(
                        input=row["input"],
                        expected=expected,
                        rubric=rubric,
                        predicted=predicted,
                        raw=raw,
                        reward=reward,
                        source="frontier",
                        latency_ms=latency,
                    )
                )
            elif gold_fallback and predicted is None:
                results.append(
                    FrontierCollectResult(
                        input=row["input"],
                        expected=expected,
                        rubric=rubric,
                        predicted=expected,
                        raw=json.dumps(expected.model_dump()),
                        reward=1.0,
                        source="gold_fallback",
                        latency_ms=latency,
                    )
                )

    return results


def write_frontier_rlvr_queue(
    repo_root: Path,
    collected: list[FrontierCollectResult],
    path: Path | None = None,
) -> Path:
    """Write SampleResult-compatible rows to rlvr_queue.jsonl."""
    winners = [
        SampleResult(
            input=item.input,
            expected=item.expected,
            rubric=item.rubric,
            predicted=item.predicted,
            raw=item.raw,
            reward=item.reward,
        )
        for item in collected
        if item.predicted is not None
    ]
    return write_rlvr_training_queue(repo_root, winners, path)


def summarize_frontier_collection(collected: list[FrontierCollectResult]) -> dict[str, Any]:
    frontier = [c for c in collected if c.source == "frontier"]
    gold = [c for c in collected if c.source == "gold_fallback"]
    return {
        "total_rows": len(collected),
        "frontier_winners": len(frontier),
        "gold_fallback_rows": len(gold),
        "avg_reward": sum(c.reward for c in collected) / len(collected) if collected else 0.0,
        "avg_latency_ms": sum(c.latency_ms for c in collected) / len(collected) if collected else 0.0,
        "frontier_avg_reward": sum(c.reward for c in frontier) / len(frontier) if frontier else 0.0,
    }
