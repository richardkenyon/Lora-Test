from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

from sovereign_slm.curriculum import apply_curriculum, ood_rubrics_path
from sovereign_slm.eval_case_sets import novel_eval_cases_path
from sovereign_slm.eval_reliability import run_reliability_eval
from sovereign_slm.eval_runner import run_rubric_eval
from sovereign_slm.feedback import (
    clear_training_queue,
    ingest_feedback_to_queue,
    training_queue_path,
)
from sovereign_slm.registry import (
    ModelRun,
    RunMetrics,
    active_adapter_path,
    ensure_bootstrap_active,
    load_registry,
    new_run_id,
    promote_run,
    register_run,
    registry_summary,
)
from sovereign_slm.promotion import evaluate_promotion_gates
from sovereign_slm.flywheel_config import flywheel_config_path, load_flywheel_config


def eval_settings(cfg: dict[str, Any]) -> dict[str, Any]:
    ev = cfg.get("eval") or {}
    return {
        "use_rag": bool(ev.get("use_rag", True)),
        "rag_top_k": int(ev.get("rag_top_k", 5)),
    }


def merge_training_data(repo_root: Path) -> Path:
    """Combine base train.jsonl + feedback queue into flywheel train set."""
    out_dir = repo_root / "data" / "flywheel"
    out_dir.mkdir(parents=True, exist_ok=True)
    merged = out_dir / "train.jsonl"
    valid = out_dir / "valid.jsonl"

    sources = [repo_root / "data" / "train.jsonl"]
    queue = training_queue_path(repo_root)
    if queue.exists():
        sources.append(queue)
    rlvr_queue = repo_root / "data" / "feedback" / "rlvr_queue.jsonl"
    if rlvr_queue.exists():
        sources.append(rlvr_queue)

    with merged.open("w", encoding="utf-8") as out:
        for source in sources:
            if not source.exists():
                continue
            for line in source.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    out.write(line.strip() + "\n")

    base_valid = repo_root / "data" / "valid.jsonl"
    if base_valid.exists():
        shutil.copy2(base_valid, valid)
    return out_dir


def write_flywheel_train_config(
    repo_root: Path,
    *,
    data_dir: Path,
    adapter_path: Path,
    iters: int,
    template_path: Path,
) -> Path:
    template = yaml.safe_load(template_path.read_text(encoding="utf-8"))
    template["data"] = str(data_dir.relative_to(repo_root))
    template["adapter_path"] = str(adapter_path.relative_to(repo_root))
    template["iters"] = iters

    active = active_adapter_path(repo_root)
    resume_file = active / "adapters.safetensors"
    if resume_file.exists():
        template["resume_adapter_file"] = str(resume_file.relative_to(repo_root))

    out = repo_root / "configs" / "_flywheel_train_active.yaml"
    out.write_text(yaml.dump(template, sort_keys=False), encoding="utf-8")
    return out


def run_mlx_training(repo_root: Path, config_path: Path) -> None:
    cmd = [sys.executable, "-m", "mlx_lm", "lora", "--config", str(config_path)]
    subprocess.run(cmd, cwd=repo_root, check=True)


def evaluate_adapter(
    repo_root: Path,
    adapter_path: Path,
    rubrics_path: Path,
    *,
    model: str,
    max_samples: int,
    use_rag: bool = True,
    rag_top_k: int = 5,
) -> dict[str, Any]:
    return run_rubric_eval(
        repo_root,
        adapter_path,
        rubrics_path,
        model=model,
        max_samples=max_samples,
        use_rag=use_rag,
        rag_top_k=rag_top_k,
        apply_guards=True,
    )


def evaluate_reliability(
    repo_root: Path,
    adapter_path: Path,
    rubrics_path: Path,
    *,
    model: str,
    max_samples: int = 10,
    draws: int = 4,
    temperature: float = 0.7,
    use_rag: bool = True,
    rag_top_k: int = 5,
    pass_threshold: float = 0.90,
) -> dict[str, Any]:
    """Tacit-style variance check: pass@1, pass@k, worst-of-k on same prompts."""
    return run_reliability_eval(
        repo_root,
        adapter_path,
        rubrics_path,
        model=model,
        max_samples=max_samples,
        k=draws,
        temperature=temperature,
        pass_threshold=pass_threshold,
        use_rag=use_rag,
        rag_top_k=rag_top_k,
        apply_guards=False,
    )


def try_grpo_refinement(repo_root: Path, run_id: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """Optional CUDA GRPO pass after SFT (skipped when disabled or no GPU)."""
    grpo_cfg = cfg.get("grpo") or {}
    if not grpo_cfg.get("enabled"):
        return {"skipped": True, "reason": "grpo.enabled is false"}

    rubrics_rel = grpo_cfg.get("rubrics_path", "data/rubrics.jsonl")
    rubrics_path = repo_root / rubrics_rel
    output_dir = repo_root / "outputs" / "runs" / run_id / "grpo"

    try:
        from sovereign_slm.grpo_train import run_grpo_training

        saved = run_grpo_training(
            rubrics_path=rubrics_path,
            output_dir=output_dir,
            model_name=grpo_cfg.get("model_name", "Qwen/Qwen3-1.7B"),
            max_samples=int(grpo_cfg.get("max_samples", 50)),
            num_generations=int(grpo_cfg.get("num_generations", 4)),
            max_steps=int(grpo_cfg.get("max_steps", 30)),
            lora_rank=int(grpo_cfg.get("lora_rank", 16)),
        )
        return {
            "skipped": False,
            "status": "completed",
            "output_dir": str(saved.relative_to(repo_root) if saved.is_relative_to(repo_root) else saved),
        }
    except RuntimeError as exc:
        return {"skipped": True, "reason": str(exc)}


def run_train_cycle(repo_root: Path) -> ModelRun:
    cfg = load_flywheel_config(repo_root)
    ensure_bootstrap_active(repo_root)

    curriculum_plan = apply_curriculum(repo_root, cfg)
    reviewer_cfg = cfg.get("reviewer") or {}
    dual_review = bool(reviewer_cfg.get("dual_review", False))
    ood_repeats = int((cfg.get("curriculum") or {}).get("ood_repeats", 3))

    added = ingest_feedback_to_queue(repo_root, ood_repeats=ood_repeats, dual_review=dual_review)

    # RLVR on OOD-derived rubrics when present
    rlvr_cfg = cfg.get("rlvr") or {}
    ood_rubrics = ood_rubrics_path(repo_root)
    if ood_rubrics.exists() and curriculum_plan.ood_rubric_rows:
        from sovereign_slm.rlvr import collect_best_of_n, write_rlvr_training_queue

        base_model = cfg.get("base_model", "mlx-community/Qwen3-1.7B-4bit")
        draws = int(rlvr_cfg.get("draws", 4)) + curriculum_plan.rlvr_draws_boost
        winners = collect_best_of_n(
            repo_root,
            ood_rubrics,
            model=base_model,
            adapter_path=active_adapter_path(repo_root),
            draws=draws,
            temperature=float(rlvr_cfg.get("temperature", 0.7)),
            min_reward=float(rlvr_cfg.get("min_reward", 0.80)),
            max_samples=len(curriculum_plan.ood_rubric_rows),
            use_rag=eval_settings(cfg)["use_rag"],
            rag_top_k=eval_settings(cfg)["rag_top_k"],
        )
        if winners:
            write_rlvr_training_queue(repo_root, winners)

    data_dir = merge_training_data(repo_root)

    run_id = new_run_id()
    candidate_adapter = repo_root / "outputs" / "runs" / run_id / "adapters"
    candidate_adapter.mkdir(parents=True, exist_ok=True)

    template = repo_root / cfg.get("train_config", "configs/qwen3_lora_flywheel.yaml")
    if not template.exists():
        template = repo_root / "configs/qwen3_lora.yaml"

    iters = int(cfg.get("train", {}).get("iters", 200))
    config_path = write_flywheel_train_config(
        repo_root,
        data_dir=data_dir,
        adapter_path=candidate_adapter,
        iters=iters,
        template_path=template,
    )

    run_mlx_training(repo_root, config_path)

    promo = cfg.get("promotion", {})
    ev = eval_settings(cfg)
    base_model = cfg.get("base_model", "mlx-community/Qwen3-1.7B-4bit")

    test_metrics = evaluate_adapter(
        repo_root,
        candidate_adapter,
        repo_root / "data" / "rubrics.jsonl",
        model=base_model,
        max_samples=int(promo.get("max_samples_test", 150)),
        use_rag=ev["use_rag"],
        rag_top_k=ev["rag_top_k"],
    )

    feedback_metrics: dict[str, Any] = {"average_score": None, "samples": 0}
    feedback_rubrics = repo_root / "data" / "feedback" / "holdout.jsonl"
    if feedback_rubrics.exists():
        feedback_metrics = evaluate_adapter(
            repo_root,
            candidate_adapter,
            feedback_rubrics,
            model=base_model,
            max_samples=int(promo.get("max_samples_feedback", 50)),
            use_rag=ev["use_rag"],
            rag_top_k=ev["rag_top_k"],
        )

    novel_metrics: dict[str, Any] = {"average_score": None, "samples": 0, "decision_match_rate": None}
    novel_path = novel_eval_cases_path(repo_root)
    if novel_path.exists():
        novel_metrics = evaluate_adapter(
            repo_root,
            candidate_adapter,
            novel_path,
            model=base_model,
            max_samples=int(promo.get("max_samples_novel", 0)),
            use_rag=ev["use_rag"],
            rag_top_k=ev["rag_top_k"],
        )

    rel_cfg = cfg.get("reliability") or {}
    reliability = evaluate_reliability(
        repo_root,
        candidate_adapter,
        repo_root / "data" / "rubrics.jsonl",
        model=base_model,
        max_samples=int(rel_cfg.get("max_samples", min(10, int(promo.get("max_samples_test", 150))))),
        draws=int(rel_cfg.get("draws", 4)),
        temperature=float(rel_cfg.get("temperature", 0.7)),
        pass_threshold=float(rel_cfg.get("pass_threshold", 0.90)),
        use_rag=ev["use_rag"],
        rag_top_k=ev["rag_top_k"],
    )

    grpo_result = try_grpo_refinement(repo_root, run_id, cfg)

    metrics = RunMetrics(
        test_rubric_avg=test_metrics["average_score"],
        feedback_rubric_avg=feedback_metrics.get("average_score"),
        novel_rubric_avg=novel_metrics.get("average_score"),
        novel_decision_match_rate=novel_metrics.get("decision_match_rate"),
        worst_of_k_avg=reliability.get("worst_of_k_avg"),
        pass_at_1_avg=reliability.get("pass_at_1_avg"),
        samples=test_metrics["samples"],
    )

    run = register_run(
        repo_root,
        run_id,
        candidate_adapter,
        base_model=cfg.get("base_model", "mlx-community/Qwen3-1.7B-4bit"),
        metrics=metrics,
        status="candidate",
        notes=f"Flywheel cycle; ingested {added} feedback rows",
    )

    report = {
        "run_id": run_id,
        "ingested_feedback_rows": added,
        "curriculum": {
            "ood_pending": curriculum_plan.ood_pending,
            "ood_repeats": curriculum_plan.ood_repeats,
            "rlvr_draws_boost": curriculum_plan.rlvr_draws_boost,
            "notes": curriculum_plan.notes,
        },
        "test": test_metrics,
        "feedback": feedback_metrics,
        "novel": novel_metrics,
        "reliability": reliability,
        "grpo": grpo_result,
        "eval": ev,
        "candidate_adapter": str(candidate_adapter.relative_to(repo_root)),
    }
    report_path = repo_root / "outputs" / "runs" / run_id / "eval_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    clear_training_queue(repo_root)
    return run


def maybe_promote(repo_root: Path, run_id: str, *, force: bool = False) -> bool:
    cfg = load_flywheel_config(repo_root)
    promo = cfg.get("promotion", {})
    registry = load_registry(repo_root)
    if run_id not in registry.runs:
        raise KeyError(run_id)

    candidate = registry.runs[run_id]
    report_path = repo_root / "outputs" / "runs" / run_id / "eval_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}

    gate_result = evaluate_promotion_gates(
        candidate=candidate,
        registry=registry,
        report=report,
        promo=promo,
    )
    report["promotion_gates"] = gate_result
    if report_path.exists():
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if force or gate_result["passes"]:
        promote_run(repo_root, run_id)
        return True
    return False


def promotion_status(repo_root: Path, run_id: str) -> dict[str, Any]:
    """Inspect promotion gates for a candidate run (no side effects)."""
    cfg = load_flywheel_config(repo_root)
    registry = load_registry(repo_root)
    if run_id not in registry.runs:
        raise KeyError(run_id)
    report_path = repo_root / "outputs" / "runs" / run_id / "eval_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    return evaluate_promotion_gates(
        candidate=registry.runs[run_id],
        registry=registry,
        report=report,
        promo=cfg.get("promotion", {}),
    )


def status(repo_root: Path) -> dict[str, Any]:
    ensure_bootstrap_active(repo_root)
    registry = load_registry(repo_root)
    from sovereign_slm.feedback import load_events
    from sovereign_slm.multi_review import list_pending_second

    cfg = load_flywheel_config(repo_root)
    curriculum_plan = apply_curriculum(repo_root, cfg)
    pending = load_events(repo_root, ingested=False)
    queue = training_queue_path(repo_root)
    return {
        "registry": registry_summary(registry),
        "active_adapter": str(active_adapter_path(repo_root).relative_to(repo_root)),
        "pending_feedback_events": len(pending),
        "pending_second_review": len(list_pending_second(repo_root)),
        "ood_pending": curriculum_plan.ood_pending,
        "training_queue_rows": (
            len([l for l in queue.read_text(encoding="utf-8").splitlines() if l.strip()])
            if queue.exists()
            else 0
        ),
    }
