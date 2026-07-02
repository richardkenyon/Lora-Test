"""Tests for replay regret labelling and reward."""

from __future__ import annotations

from pathlib import Path

from sovereign_slm.feedback import FeedbackLabel, load_events
from sovereign_slm.replay import ReplayCase, load_replay_cases, outcome_from_prediction, summarize_outcomes
from sovereign_slm.reward import rubric_reward
from sovereign_slm.review import build_feedback_event, log_feedback_event
from sovereign_slm.schemas import Decision, RiskLevel, Rubric, TriageOutput
from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway


def _triage(decision: Decision) -> TriageOutput:
    return TriageOutput(
        decision=decision,
        risk_level=RiskLevel.MEDIUM,
        primary_ipp="IPP 10",
        relevant_ipps=["IPP 10"],
        legislative_pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
        lawful_basis=LawfulBasis.DIRECTLY_RELATED,
        reasoning_summary="test",
        recommended_next_step="test",
        confidence=0.8,
        ipp12_gateway=IPP12Gateway.NOT_APPLICABLE,
    )


def test_rubric_reward_perfect_match():
    expected = _triage(Decision.PROCEED)
    rubric = Rubric(must_cite_ipp10_or_11=True, primary_ipp="IPP 10")
    score = rubric_reward(expected, expected, rubric)
    assert score == 1.0


def test_replay_regret_agency_gap(tmp_path: Path):
    holdout = Path(__file__).resolve().parents[1] / "data" / "feedback" / "holdout.jsonl"
    cases = load_replay_cases(holdout)
    assert len(cases) >= 1
    tourism = next(c for c in cases if c.case_id == "holdout-wellington-tourism")
    predicted = _triage(Decision.REJECT)
    outcome = outcome_from_prediction(tourism, predicted=predicted, raw="{}")
    assert outcome.regret == "agency_gap_vs_rubric_gold"


def test_build_feedback_event_roundtrip(tmp_path: Path):
    parsed = _triage(Decision.ASK)
    event = build_feedback_event(
        scenario="scenario text",
        model_output_raw="raw",
        model_output=parsed,
        label=FeedbackLabel.ACCEPT,
        run_id="run-1",
    )
    log_feedback_event(tmp_path, event)
    loaded = load_events(tmp_path)
    assert len(loaded) == 1
    assert loaded[0].label == FeedbackLabel.ACCEPT
