"""Adversarial eval cases — reasoning veto targets."""

from __future__ import annotations

from pathlib import Path

from sovereign_slm.adversarial_eval_cases import build_adversarial_eval_cases, export_adversarial_eval_cases
from sovereign_slm.replay import load_replay_cases
from sovereign_slm.scoring import score_prediction


def test_adversarial_case_count():
    cases = build_adversarial_eval_cases()
    assert len(cases) >= 6
    assert all(c.eval_set == "adversarial" for c in cases)


def test_adversarial_gold_self_scores(tmp_path: Path):
    path = export_adversarial_eval_cases(tmp_path / "adversarial.jsonl")
    for case in load_replay_cases(path):
        scored = score_prediction(case.expected, case.expected, case.rubric)
        assert scored["score"] == 1.0, case.case_id


def test_wrong_pathway_prediction_gets_veto():
    cases = build_adversarial_eval_cases()
    target = next(c for c in cases if c.case_id == "adv-wrong-pathway-same-decision")
    from sovereign_slm.nz_law import LegislativePathway
    from sovereign_slm.schemas import TriageOutput

    wrong = TriageOutput.model_validate(target.expected.model_dump())
    wrong.legislative_pathway = LegislativePathway.IPP10_DIRECTLY_RELATED
    wrong.reasoning_summary = "IPP 10 directly related to absence explanation."
    scored = score_prediction(target.expected, wrong, target.rubric)
    assert scored["decision_match"] is True
    assert scored["reasoning_veto"] is True
    assert scored["score"] == 0.0
