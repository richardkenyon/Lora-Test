"""Curriculum, journey, and multi-reviewer tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from sovereign_slm.curriculum import plan_curriculum
from sovereign_slm.feedback import FeedbackLabel, append_event, ingest_feedback_to_queue
from sovereign_slm.journey import ScenarioType, flatten_journey_input, load_journey_scenarios
from sovereign_slm.multi_review import confirm_correction, list_pending_second
from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway
from sovereign_slm.review import build_feedback_event
from sovereign_slm.schemas import Decision, RiskLevel, TriageOutput


def _triage() -> TriageOutput:
    return TriageOutput(
        decision=Decision.ASK,
        risk_level=RiskLevel.HIGH,
        primary_ipp="IPP 12",
        relevant_ipps=["IPP 12"],
        legislative_pathway=LegislativePathway.IPP12_UNKNOWN,
        lawful_basis=LawfulBasis.UNCLEAR,
        reasoning_summary="test",
        recommended_next_step="test",
        confidence=0.7,
        ipp12_gateway=IPP12Gateway.UNKNOWN,
        overseas_disclosure=True,
    )


def test_journey_flatten_includes_turns():
    path = Path(__file__).resolve().parents[1] / "data" / "journey_scenarios.jsonl"
    scenarios = load_journey_scenarios(path)
    assert len(scenarios) >= 1
    text = flatten_journey_input(scenarios[0])
    assert "Briefing" in text or "Officer" in text
    assert scenarios[0].scenario_type == ScenarioType.JOURNEY


def test_ood_curriculum_builds_rubric_rows(tmp_path: Path):
    append_event(
        tmp_path,
        build_feedback_event(
            scenario="Novel biometric gate scenario at regional council",
            model_output_raw="{}",
            model_output=_triage(),
            label=FeedbackLabel.OOD,
            corrected_output=_triage(),
        ),
    )
    plan = plan_curriculum(tmp_path, {"curriculum": {"ood_repeats": 3}})
    assert plan.ood_pending == 1
    assert len(plan.ood_rubric_rows) == 1


def test_dual_review_blocks_ingest_until_confirm(tmp_path: Path):
    event = build_feedback_event(
        scenario="test",
        model_output_raw="{}",
        model_output=_triage(),
        label=FeedbackLabel.CORRECT,
        corrected_output=_triage(),
        reviewer_id="alice",
        dual_review=True,
    )
    append_event(tmp_path, event)
    added = ingest_feedback_to_queue(tmp_path, dual_review=True)
    assert added == 0
    assert len(list_pending_second(tmp_path)) == 1

    confirm_correction(tmp_path, event.event_id, "bob")
    added = ingest_feedback_to_queue(tmp_path, dual_review=True)
    assert added == 1


def test_ood_repeats_in_queue(tmp_path: Path):
    append_event(
        tmp_path,
        build_feedback_event(
            scenario="ood case",
            model_output_raw="{}",
            model_output=_triage(),
            label=FeedbackLabel.OOD,
        ),
    )
    added = ingest_feedback_to_queue(tmp_path, ood_repeats=3)
    assert added == 3
