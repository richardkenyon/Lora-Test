"""Real-world OPC case library — structure, sources, and rubric self-consistency."""

from __future__ import annotations

from pathlib import Path

import pytest

from sovereign_slm.real_world_cases import (
    build_real_world_cases,
    export_real_world_cases,
    polarity_counts,
    real_world_cases_path,
)
from sovereign_slm.replay import load_replay_cases
from sovereign_slm.scoring import score_prediction


@pytest.fixture(scope="module")
def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def cases_jsonl(repo_root: Path) -> Path:
    path = repo_root / "data" / "real_world_cases.jsonl"
    export_real_world_cases(path)
    return path


def test_real_world_case_count_and_balance():
    cases = build_real_world_cases()
    counts = polarity_counts(cases)
    assert len(cases) >= 10
    assert counts["positive"] >= 4
    assert counts["negative"] >= 4


def test_each_case_has_opc_source_metadata():
    for case in build_real_world_cases():
        assert case.source_title
        assert case.source_url.startswith("https://www.privacy.org.nz/")
        assert case.source_summary
        assert case.polarity in {"positive", "negative"}
        assert case.case_id.startswith("opc-")


def test_jsonl_round_trip_and_replay_load(cases_jsonl: Path):
    rows = load_replay_cases(cases_jsonl)
    assert len(rows) == len(build_real_world_cases())
    ids = [row.case_id for row in rows]
    assert len(ids) == len(set(ids))


def test_gold_labels_self_score_perfectly():
    for case in build_real_world_cases():
        scored = score_prediction(case.expected, case.expected, case.rubric)
        assert scored["score"] == 1.0
        assert scored["decision_match"] is True


def test_polarity_aligns_with_decision_outcome():
    for case in build_real_world_cases():
        if case.polarity == "positive":
            assert case.expected.decision.value in {
                "proceed_with_controls",
                "ask_clarifying_question",
            }
        else:
            assert case.expected.decision.value in {
                "reject_or_redesign",
                "escalate_to_privacy_owner",
                "ask_clarifying_question",
            }


def test_ipp_coverage_spans_multiple_principles():
    primaries = {case.expected.primary_ipp for case in build_real_world_cases()}
    assert "IPP 11" in primaries
    assert "IPP 12" in primaries
    assert "IPP 5" in primaries
    assert len(primaries) >= 6
