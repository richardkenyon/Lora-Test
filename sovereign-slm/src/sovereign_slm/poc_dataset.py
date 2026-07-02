"""POC synthetic dataset generation — catalog + POC suite + rubrics for training."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from sovereign_slm.generator import (
    _from_curated,
    _mutate_narrative,
    coverage_report,
    to_mlx_chat,
    write_jsonl,
    write_rubrics,
)
from sovereign_slm.scenario_catalog import CuratedScenario, build_catalog
from sovereign_slm.schemas import TrainingExample
from sovereign_slm.synthetic_poc_suite import build_poc_synthetic_suite


def poc_synthetic_dir(repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return root / "data" / "poc_synthetic"


def _all_curated(include_catalog: bool, include_poc_suite: bool) -> list[CuratedScenario]:
    items: list[CuratedScenario] = []
    if include_catalog:
        items.extend(build_catalog())
    if include_poc_suite:
        items.extend(build_poc_synthetic_suite())
    return items


def _examples_from_curated(
    curated: list[CuratedScenario],
    rng: random.Random,
    *,
    mutate_rate: float,
) -> list[TrainingExample]:
    examples: list[TrainingExample] = []
    for item in curated:
        examples.append(_from_curated(item, rng, mutate=rng.random() < mutate_rate))
    return examples


def _user_texts(examples: list[TrainingExample]) -> set[str]:
    return {ex.input.strip() for ex in examples}


def verify_poc_isolation(repo_root: Path) -> list[str]:
    """Ensure POC narratives do not overlap novel eval inputs."""
    from sovereign_slm.eval_case_sets import novel_eval_cases_path
    from sovereign_slm.scoring import load_rubric_rows

    novel_path = novel_eval_cases_path(repo_root)
    if not novel_path.exists():
        return []
    novel_inputs = {row["input"].strip() for row in load_rubric_rows(novel_path)}
    poc_rubrics = poc_synthetic_dir(repo_root) / "rubrics_augment.jsonl"
    if not poc_rubrics.exists():
        return []
    violations: list[str] = []
    for row in load_rubric_rows(poc_rubrics):
        text = row["input"].strip()
        if text in novel_inputs:
            violations.append(f"POC rubric overlaps novel eval: {text[:80]!r}…")
    return violations


def generate_poc_dataset(
    repo_root: Path,
    *,
    seed: int = 42,
    mutate_rate: float = 0.35,
    include_catalog: bool = True,
    include_poc_suite: bool = True,
    extra_mutations: int = 200,
) -> dict[str, Any]:
    """Write POC synthetic pack under data/poc_synthetic/."""
    rng = random.Random(seed)
    curated = _all_curated(include_catalog, include_poc_suite)

    base_examples = _examples_from_curated(curated, rng, mutate_rate=0.0)
    mutated_examples = _examples_from_curated(curated, rng, mutate_rate=mutate_rate)

    # Extra mutations for volume (city/agency variants)
    extra: list[TrainingExample] = []
    for _ in range(extra_mutations):
        item = rng.choice(curated)
        extra.append(_from_curated(item, rng, mutate=True))

    train_augment = base_examples + mutated_examples + extra
    rng.shuffle(train_augment)

    out_dir = poc_synthetic_dir(repo_root)
    out_dir.mkdir(parents=True, exist_ok=True)

    write_jsonl(train_augment, out_dir / "train_augment.jsonl")
    write_rubrics(base_examples, out_dir / "rubrics_augment.jsonl")

    # Frontier / RLVR source: gold rubrics + harder mutated prompts (no label leak in input alone)
    frontier_rows: list[TrainingExample] = []
    for item in curated:
        frontier_rows.append(_from_curated(item, rng, mutate=rng.random() < 0.5))
    write_rubrics(frontier_rows, out_dir / "rubrics_frontier_collect.jsonl")

    report = {
        "catalog_scenarios": len(build_catalog()) if include_catalog else 0,
        "poc_suite_scenarios": len(build_poc_synthetic_suite()) if include_poc_suite else 0,
        "train_augment_rows": len(train_augment),
        "rubrics_augment_rows": len(base_examples),
        "rubrics_frontier_collect_rows": len(frontier_rows),
        "coverage": coverage_report(train_augment),
        "seed": seed,
        "mutate_rate": mutate_rate,
        "extra_mutations": extra_mutations,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    violations = verify_poc_isolation(repo_root)
    report["novel_isolation_violations"] = violations
    return report


def append_poc_train_to_queue(repo_root: Path, *, limit: int = 0) -> int:
    """Append MLX chat rows from train_augment into flywheel training queue."""
    from sovereign_slm.feedback import training_queue_path

    src = poc_synthetic_dir(repo_root) / "train_augment.jsonl"
    if not src.exists():
        raise FileNotFoundError(f"Missing {src} — run generate_poc_suite first")

    lines = [line for line in src.read_text(encoding="utf-8").splitlines() if line.strip()]
    if limit > 0:
        lines = lines[:limit]

    queue = training_queue_path(repo_root)
    queue.parent.mkdir(parents=True, exist_ok=True)
    with queue.open("a", encoding="utf-8") as handle:
        for line in lines:
            handle.write(line.strip() + "\n")
    return len(lines)
