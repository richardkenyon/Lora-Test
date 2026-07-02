"""Lightweight flywheel YAML config (no MLX / training imports)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def flywheel_config_path(repo_root: Path) -> Path:
    return repo_root / "configs" / "flywheel.yaml"


def load_flywheel_config(repo_root: Path) -> dict[str, Any]:
    path = flywheel_config_path(repo_root)
    if not path.exists():
        return {
            "base_model": "mlx-community/Qwen3-1.7B-4bit",
            "train_config": "configs/qwen3_lora_flywheel.yaml",
            "eval": {"use_rag": True, "rag_top_k": 5},
            "promotion": {
                "min_test_rubric_avg": 0.90,
                "min_improvement": 0.0,
                "max_samples_test": 150,
                "max_samples_feedback": 50,
            },
            "train": {"iters": 200, "merge_feedback": True},
        }
    return yaml.safe_load(path.read_text(encoding="utf-8"))
