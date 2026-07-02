"""Promotion gate tests."""

from __future__ import annotations

from sovereign_slm.promotion import evaluate_promotion_gates
from sovereign_slm.registry import ModelRun, Registry, RunMetrics


def _run(**metrics: float) -> ModelRun:
    return ModelRun(
        run_id="run-test",
        adapter_path="outputs/runs/run-test/adapters",
        created_at="2026-01-01T00:00:00Z",
        metrics=RunMetrics(
            test_rubric_avg=metrics.get("test", 0.95),
            novel_rubric_avg=metrics.get("novel", 0.80),
            novel_decision_match_rate=metrics.get("novel_decision", 0.70),
            worst_of_k_avg=metrics.get("worst_of_k", 0.75),
        ),
    )


def test_promotion_passes_all_gates():
    registry = Registry(active_run_id="run-active", runs={"run-active": _run(test=0.92)})
    result = evaluate_promotion_gates(
        candidate=_run(),
        registry=registry,
        report={},
        promo={
            "min_test_rubric_avg": 0.90,
            "min_improvement": 0.0,
            "min_novel_rubric_avg": 0.75,
            "min_novel_decision_match": 0.65,
            "min_worst_of_k_avg": 0.70,
            "require_novel_eval": True,
            "require_reliability": True,
        },
    )
    assert result["passes"] is True


def test_promotion_blocked_on_novel_floor():
    registry = Registry()
    result = evaluate_promotion_gates(
        candidate=_run(novel=0.60),
        registry=registry,
        report={},
        promo={"min_novel_rubric_avg": 0.75, "require_novel_eval": True, "require_reliability": False},
    )
    assert result["passes"] is False
    assert result["gates"]["novel_rubric_floor"]["pass"] is False


def test_promotion_blocked_on_worst_of_k():
    registry = Registry()
    result = evaluate_promotion_gates(
        candidate=_run(worst_of_k=0.55),
        registry=registry,
        report={},
        promo={"min_worst_of_k_avg": 0.70, "require_novel_eval": False, "require_reliability": True},
    )
    assert result["passes"] is False
    assert result["gates"]["worst_of_k_floor"]["pass"] is False


def test_promotion_reads_metrics_from_report_fallback():
    registry = Registry()
    candidate = ModelRun(
        run_id="run-test",
        adapter_path="outputs/runs/run-test/adapters",
        created_at="2026-01-01T00:00:00Z",
        metrics=RunMetrics(test_rubric_avg=0.95),
    )
    report = {
        "novel": {"average_score": 0.82, "decision_match_rate": 0.71},
        "reliability": {"worst_of_k_avg": 0.74},
    }
    result = evaluate_promotion_gates(
        candidate=candidate,
        registry=registry,
        report=report,
        promo={
            "min_test_rubric_avg": 0.90,
            "min_novel_rubric_avg": 0.75,
            "min_novel_decision_match": 0.65,
            "min_worst_of_k_avg": 0.70,
            "require_novel_eval": True,
            "require_reliability": True,
        },
    )
    assert result["passes"] is True
