from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class RunMetrics(BaseModel):
    test_rubric_avg: float | None = None
    feedback_rubric_avg: float | None = None
    novel_rubric_avg: float | None = None
    novel_decision_match_rate: float | None = None
    worst_of_k_avg: float | None = None
    pass_at_1_avg: float | None = None
    samples: int | None = None


class ModelRun(BaseModel):
    run_id: str
    adapter_path: str
    created_at: str
    status: str = "candidate"  # candidate | active | archived
    base_model: str = "mlx-community/Qwen3-1.7B-4bit"
    metrics: RunMetrics = Field(default_factory=RunMetrics)
    notes: str = ""


class Registry(BaseModel):
    active_run_id: str | None = None
    runs: dict[str, ModelRun] = Field(default_factory=dict)


def registry_path(repo_root: Path) -> Path:
    return repo_root / "outputs" / "registry.json"


def load_registry(repo_root: Path) -> Registry:
    path = registry_path(repo_root)
    if not path.exists():
        return Registry()
    return Registry.model_validate(json.loads(path.read_text(encoding="utf-8")))


def save_registry(repo_root: Path, registry: Registry) -> None:
    path = registry_path(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(registry.model_dump_json(indent=2), encoding="utf-8")


def active_adapter_path(repo_root: Path) -> Path:
    registry = load_registry(repo_root)
    if registry.active_run_id and registry.active_run_id in registry.runs:
        return repo_root / registry.runs[registry.active_run_id].adapter_path
    return repo_root / "outputs" / "adapters"


def new_run_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return f"run-{stamp}"


def register_run(
    repo_root: Path,
    run_id: str,
    adapter_path: Path,
    *,
    base_model: str,
    metrics: RunMetrics | None = None,
    status: str = "candidate",
    notes: str = "",
) -> ModelRun:
    registry = load_registry(repo_root)
    rel = adapter_path.relative_to(repo_root) if adapter_path.is_relative_to(repo_root) else adapter_path
    run = ModelRun(
        run_id=run_id,
        adapter_path=str(rel),
        created_at=datetime.now(timezone.utc).isoformat(),
        status=status,
        base_model=base_model,
        metrics=metrics or RunMetrics(),
        notes=notes,
    )
    registry.runs[run_id] = run
    if status == "active":
        for other_id, other in registry.runs.items():
            if other_id != run_id and other.status == "active":
                other.status = "archived"
        registry.active_run_id = run_id
    save_registry(repo_root, registry)
    return run


def promote_run(repo_root: Path, run_id: str, *, dest_adapter: Path | None = None) -> None:
    registry = load_registry(repo_root)
    if run_id not in registry.runs:
        raise KeyError(f"Unknown run_id: {run_id}")

    run = registry.runs[run_id]
    source = repo_root / run.adapter_path
    if not source.exists():
        raise FileNotFoundError(f"Adapter not found: {source}")

    dest = dest_adapter or (repo_root / "outputs" / "adapters")
    dest.mkdir(parents=True, exist_ok=True)
    for item in source.iterdir():
        if item.is_file():
            shutil.copy2(item, dest / item.name)

    for other_id, other in registry.runs.items():
        if other.status == "active":
            other.status = "archived"
    run.status = "active"
    run.adapter_path = str(dest.relative_to(repo_root))
    registry.active_run_id = run_id
    save_registry(repo_root, registry)


def ensure_bootstrap_active(repo_root: Path) -> None:
    """Register the default adapters folder if no registry exists yet."""
    registry = load_registry(repo_root)
    default = repo_root / "outputs" / "adapters" / "adapters.safetensors"
    if registry.active_run_id or not default.exists():
        return

    metrics = RunMetrics()
    eval_summary = repo_root / "outputs" / "eval_runs" / "latest.json"
    if eval_summary.exists():
        payload = json.loads(eval_summary.read_text(encoding="utf-8"))
        metrics = RunMetrics(
            test_rubric_avg=payload.get("average_score"),
            samples=payload.get("samples"),
        )

    register_run(
        repo_root,
        "run-bootstrap",
        repo_root / "outputs" / "adapters",
        base_model="mlx-community/Qwen3-1.7B-4bit",
        metrics=metrics,
        status="active",
        notes="Bootstrap from initial SFT training",
    )


def registry_summary(registry: Registry) -> dict[str, Any]:
    return {
        "active_run_id": registry.active_run_id,
        "runs": {k: v.model_dump() for k, v in registry.runs.items()},
    }
