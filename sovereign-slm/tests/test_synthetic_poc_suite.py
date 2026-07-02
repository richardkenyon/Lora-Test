"""POC synthetic suite tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from sovereign_slm.poc_dataset import generate_poc_dataset, poc_synthetic_dir, verify_poc_isolation
from sovereign_slm.scenario_catalog import build_catalog
from sovereign_slm.scoring import load_rubric_rows, score_prediction
from sovereign_slm.synthetic_poc_suite import build_poc_synthetic_suite


def test_poc_suite_count_and_themes():
    poc = build_poc_synthetic_suite()
    assert len(poc) >= 30
    primary = {item.output.primary_ipp for item in poc}
    assert "IPP 12" in primary
    assert "IPP 11" in primary
    assert len(build_catalog()) >= 30


def test_poc_gold_self_scores():
    for item in build_poc_synthetic_suite():
        scored = score_prediction(item.output, item.output, item.rubric)
        assert scored["score"] == 1.0, item.narrative[:60]


def test_generate_poc_dataset_writes_files(tmp_path: Path):
    report = generate_poc_dataset(tmp_path, extra_mutations=10, seed=1)
    out = poc_synthetic_dir(tmp_path)
    assert (out / "train_augment.jsonl").exists()
    assert (out / "rubrics_augment.jsonl").exists()
    assert (out / "rubrics_frontier_collect.jsonl").exists()
    assert (out / "manifest.json").exists()
    assert report["train_augment_rows"] > report["rubrics_augment_rows"]
    assert report["novel_isolation_violations"] == []


def test_poc_isolation_after_export(tmp_path: Path):
    from sovereign_slm.novel_eval_cases import export_novel_eval_cases

    export_novel_eval_cases(tmp_path / "data" / "novel_eval_cases.jsonl")
    generate_poc_dataset(tmp_path, extra_mutations=5)
    # verify uses repo novel path — run on tmp with copied novel file
    novel = tmp_path / "data" / "novel_eval_cases.jsonl"
    novel.parent.mkdir(parents=True, exist_ok=True)
    export_novel_eval_cases(novel)
    rubrics = poc_synthetic_dir(tmp_path) / "rubrics_augment.jsonl"
    assert rubrics.exists()
    # manual disjoint check
    novel_inputs = {r["input"].strip() for r in load_rubric_rows(novel)}
    poc_inputs = {r["input"].strip() for r in load_rubric_rows(rubrics)}
    assert novel_inputs.isdisjoint(poc_inputs)
