"""RLVR-lite: best-of-N sampling ranked by rubric reward (MLX has no native GRPO)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sovereign_slm.generator import to_mlx_chat
from sovereign_slm.inference import generate_triage, load_model
from sovereign_slm.reward import rubric_reward
from sovereign_slm.scoring import load_rubric_rows
from sovereign_slm.schemas import Rubric, TriageOutput


@dataclass
class SampleResult:
    input: str
    expected: TriageOutput
    rubric: Rubric
    predicted: TriageOutput | None
    raw: str
    reward: float


def collect_best_of_n(
    repo_root: Path,
    rubrics_path: Path,
    *,
    model: str,
    adapter_path: Path | None,
    draws: int = 4,
    temperature: float = 0.7,
    min_reward: float = 0.85,
    max_samples: int = 50,
    use_rag: bool = True,
    rag_top_k: int = 5,
) -> list[SampleResult]:
    rows = load_rubric_rows(rubrics_path)[:max_samples]
    if not rows:
        return []

    model_obj, tokenizer = load_model(model, adapter_path)
    winners: list[SampleResult] = []

    for row in rows:
        expected = TriageOutput.model_validate(row["expected"])
        rubric = Rubric.model_validate(row["rubric"])
        best: SampleResult | None = None

        for _ in range(draws):
            result = generate_triage(
                model_obj,
                tokenizer,
                row["input"],
                temperature=temperature,
                use_rag=use_rag,
                repo_root=repo_root,
                rag_top_k=rag_top_k,
                apply_guards=False,
            )
            predicted = result.parsed
            reward = 0.0 if predicted is None else rubric_reward(expected, predicted, rubric)
            candidate = SampleResult(
                input=row["input"],
                expected=expected,
                rubric=rubric,
                predicted=predicted,
                raw=result.raw,
                reward=reward,
            )
            if best is None or candidate.reward > best.reward:
                best = candidate

        if best is not None and best.predicted is not None and best.reward >= min_reward:
            winners.append(best)

    return winners


def write_rlvr_training_queue(repo_root: Path, winners: list[SampleResult], path: Path | None = None) -> Path:
    """Append best-of-N winners as MLX chat rows for the next SFT cycle."""
    from sovereign_slm.prompts import OUTPUT_JSON_SCHEMA_HINT, SYSTEM_PROMPT

    out = path or (repo_root / "data" / "feedback" / "rlvr_queue.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    instruction = f"{SYSTEM_PROMPT}\n\nExpected JSON shape:\n{OUTPUT_JSON_SCHEMA_HINT}"

    with out.open("a", encoding="utf-8") as handle:
        for winner in winners:
            from sovereign_slm.schemas import TrainingExample

            example = TrainingExample(
                instruction=instruction,
                input=winner.input,
                output=winner.predicted,  # type: ignore[arg-type]
                rubric=winner.rubric,
            )
            handle.write(to_mlx_chat(example).model_dump_json())
            handle.write("\n")
    return out


def summarize_collection(winners: list[SampleResult], *, draws: int, min_reward: float) -> dict[str, Any]:
    return {
        "winners": len(winners),
        "avg_reward": sum(w.reward for w in winners) / len(winners) if winners else 0.0,
        "draws_per_prompt": draws,
        "min_reward": min_reward,
    }
