"""Novel held-out eval set — never trained on, isolated from synthetic rubrics."""

from __future__ import annotations

from pathlib import Path

import pytest

from sovereign_slm.eval_case_sets import (
    EVAL_ONLY_BASENAMES,
    assert_eval_only_source_allowed,
    verify_novel_eval_isolation,
)
from sovereign_slm.novel_eval_cases import build_novel_eval_cases, export_novel_eval_cases
from sovereign_slm.real_world_cases import build_real_world_cases
from sovereign_slm.replay import load_replay_cases
from sovereign_slm.scoring import score_prediction


@pytest.fixture(scope="module")
def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def novel_jsonl(repo_root: Path) -> Path:
    path = repo_root / "data" / "novel_eval_cases.jsonl"
    export_novel_eval_cases(path)
    return path


def test_novel_case_count_and_balance():
    cases = build_novel_eval_cases()
    pos = sum(1 for c in cases if c.polarity == "positive")
    neg = sum(1 for c in cases if c.polarity == "negative")
    assert len(cases) >= 12
    assert pos >= 4
    assert neg >= 6


def test_novel_disjoint_from_real_world_set():
    novel_ids = {c.case_id for c in build_novel_eval_cases()}
    real_ids = {c.case_id for c in build_real_world_cases()}
    assert novel_ids.isdisjoint(real_ids)
    novel_inputs = {c.input for c in build_novel_eval_cases()}
    real_inputs = {c.input for c in build_real_world_cases()}
    assert novel_inputs.isdisjoint(real_inputs)


def test_novel_rows_marked_eval_only(novel_jsonl: Path):
    rows = [line for line in novel_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) >= 12
    import json

    for line in rows:
        row = json.loads(line)
        assert row.get("eval_only") is True
        assert row.get("eval_set") == "novel"


def test_gold_labels_self_score(novel_jsonl: Path):
    for case in load_replay_cases(novel_jsonl):
        scored = score_prediction(case.expected, case.expected, case.rubric)
        assert scored["score"] == 1.0, case.case_id


def test_import_guard_blocks_novel_into_holdout(repo_root: Path):
    src = repo_root / "data" / "novel_eval_cases.jsonl"
    dst = repo_root / "data" / "feedback" / "holdout.jsonl"
    with pytest.raises(ValueError, match="Refusing to import"):
        assert_eval_only_source_allowed(src, target=dst)


def test_training_isolation_check_passes(repo_root: Path, novel_jsonl: Path):
    violations = verify_novel_eval_isolation(repo_root)
    assert violations == []


def test_eval_only_basenames_include_novel():
    assert "novel_eval_cases.jsonl" in EVAL_ONLY_BASENAMES
