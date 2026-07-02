"""Rubric-based reward for RLVR / best-of-N collection."""

from __future__ import annotations

from sovereign_slm.scoring import score_prediction
from sovereign_slm.schemas import Rubric, TriageOutput


def rubric_reward(
    expected: TriageOutput,
    predicted: TriageOutput,
    rubric: Rubric,
) -> float:
    """Scalar reward in [0, 1] from held-out rubric checks."""
    result = score_prediction(expected, predicted, rubric)
    return float(result["score"])


def rubric_reward_detail(
    expected: TriageOutput,
    predicted: TriageOutput,
    rubric: Rubric,
) -> dict[str, float | bool]:
    """Full rubric check breakdown plus aggregate score."""
    return score_prediction(expected, predicted, rubric)
