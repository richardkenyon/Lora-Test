"""Eval-only case sets — must never enter SFT / flywheel training data."""

from __future__ import annotations

import json
from pathlib import Path

# Never merge these into SFT / rubric training files.
EVAL_ONLY_BASENAMES: frozenset[str] = frozenset(
    {
        "novel_eval_cases.jsonl",
        "real_world_cases.jsonl",
        "adversarial_eval_cases.jsonl",
    }
)

# Novel set stays completely held out — not even promotion holdout ingest.
NOVEL_EVAL_BASENAME = "novel_eval_cases.jsonl"

NO_TRAIN_TARGET_BASENAMES: frozenset[str] = frozenset(
    {
        "train.jsonl",
        "valid.jsonl",
        "test.jsonl",
        "rubrics.jsonl",
        "training_queue.jsonl",
    }
)


def novel_eval_cases_path(repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return root / "data" / "novel_eval_cases.jsonl"


def is_eval_only_path(path: Path) -> bool:
    return path.name in EVAL_ONLY_BASENAMES


def assert_eval_only_not_target(target: Path) -> None:
    """Raise if a training path would be overwritten by eval-only data."""
    if target.name in EVAL_ONLY_BASENAMES:
        raise ValueError(f"{target.name} is eval-only and cannot be used as an ingest target")


def assert_eval_only_source_allowed(source: Path, *, target: Path) -> None:
    """Block merging eval-only gold sets into training or novel holdout paths."""
    if source.name == NOVEL_EVAL_BASENAME and target.name == "holdout.jsonl":
        raise ValueError(
            f"Refusing to import {source.name} into holdout.jsonl — "
            "novel eval must stay fully held out. Run: python scripts/eval_novel.py run"
        )
    if is_eval_only_path(source) and target.name in NO_TRAIN_TARGET_BASENAMES:
        raise ValueError(
            f"Refusing to import {source.name} into {target.name} — "
            "eval-only sets must not enter training data."
        )


def _user_texts_from_jsonl(path: Path) -> set[str]:
    texts: set[str] = set()
    if not path.exists():
        return texts
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if "input" in row:
            texts.add(row["input"].strip())
            continue
        for msg in row.get("messages", []):
            if msg.get("role") == "user":
                texts.add(str(msg.get("content", "")).strip())
    return texts


def verify_novel_eval_isolation(repo_root: Path | None = None) -> list[str]:
    """Return violation messages if novel eval inputs appear in training files."""
    root = repo_root or Path(__file__).resolve().parents[2]
    novel_path = novel_eval_cases_path(root)
    if not novel_path.exists():
        return ["novel_eval_cases.jsonl missing — run: python scripts/eval_novel.py export"]

    novel_inputs = _user_texts_from_jsonl(novel_path)
    violations: list[str] = []
    train_paths = [root / "data" / name for name in sorted(NO_TRAIN_TARGET_BASENAMES)]
    for train_path in train_paths:
        overlap = novel_inputs & _user_texts_from_jsonl(train_path)
        if overlap:
            preview = next(iter(overlap))[:80]
            violations.append(f"{train_path.name} contains novel eval input: {preview!r}…")
    return violations
