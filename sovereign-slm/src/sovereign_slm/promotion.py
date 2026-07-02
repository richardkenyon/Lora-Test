"""Promotion gate evaluation for flywheel runs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_slm.registry import ModelRun, Registry


def _metric(report: dict[str, Any], *keys: str, default: float | None = None) -> float | None:
    node: Any = report
    for key in keys:
        if not isinstance(node, dict):
            return default
        node = node.get(key)
    if node is None:
        return default
    try:
        return float(node)
    except (TypeError, ValueError):
        return default


def evaluate_promotion_gates(
    *,
    candidate: ModelRun,
    registry: Registry,
    report: dict[str, Any],
    promo: dict[str, Any],
) -> dict[str, Any]:
    """Return per-gate pass/fail and overall promotion eligibility."""
    min_test = float(promo.get("min_test_rubric_avg", 0.90))
    min_improve = float(promo.get("min_improvement", 0.0))
    min_novel = float(promo.get("min_novel_rubric_avg", 0.75))
    min_novel_decision = float(promo.get("min_novel_decision_match", 0.65))
    min_worst_of_k = float(promo.get("min_worst_of_k_avg", 0.70))
    require_novel = bool(promo.get("require_novel_eval", True))
    require_reliability = bool(promo.get("require_reliability", True))

    active_avg = 0.0
    if registry.active_run_id and registry.active_run_id in registry.runs:
        active_avg = registry.runs[registry.active_run_id].metrics.test_rubric_avg or 0.0

    candidate_avg = candidate.metrics.test_rubric_avg or 0.0
    novel_avg = candidate.metrics.novel_rubric_avg
    if novel_avg is None:
        novel_avg = _metric(report, "novel", "average_score")
    novel_decision = candidate.metrics.novel_decision_match_rate
    if novel_decision is None:
        novel_decision = _metric(report, "novel", "decision_match_rate")
    worst_of_k = candidate.metrics.worst_of_k_avg
    if worst_of_k is None:
        worst_of_k = _metric(report, "reliability", "worst_of_k_avg")
        if worst_of_k is None:
            worst_of_k = _metric(report, "reliability", "worst_case_avg")

    gates: dict[str, dict[str, Any]] = {
        "test_rubric_floor": {
            "pass": candidate_avg >= min_test,
            "value": candidate_avg,
            "threshold": min_test,
        },
        "test_rubric_improvement": {
            "pass": candidate_avg >= active_avg + min_improve,
            "value": candidate_avg,
            "threshold": active_avg + min_improve,
            "baseline": active_avg,
        },
    }

    if require_novel:
        gates["novel_rubric_floor"] = {
            "pass": novel_avg is not None and novel_avg >= min_novel,
            "value": novel_avg,
            "threshold": min_novel,
        }
        gates["novel_decision_match"] = {
            "pass": novel_decision is not None and novel_decision >= min_novel_decision,
            "value": novel_decision,
            "threshold": min_novel_decision,
        }

    if require_reliability:
        gates["worst_of_k_floor"] = {
            "pass": worst_of_k is not None and worst_of_k >= min_worst_of_k,
            "value": worst_of_k,
            "threshold": min_worst_of_k,
        }

    passes = all(g["pass"] for g in gates.values())
    return {"passes": passes, "gates": gates}
