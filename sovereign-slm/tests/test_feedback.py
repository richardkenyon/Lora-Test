"""Feedback ingest behaviour."""

from __future__ import annotations

from pathlib import Path

from sovereign_slm.feedback import FeedbackEvent, FeedbackLabel, append_event, ingest_feedback_to_queue, new_event_id, now_iso


def test_reject_marks_ingested(tmp_path: Path):
    repo = tmp_path
    append_event(
        repo,
        FeedbackEvent(
            event_id=new_event_id(),
            timestamp=now_iso(),
            run_id=None,
            scenario="test",
            model_output_raw="{}",
            model_output=None,
            label=FeedbackLabel.REJECT,
        ),
    )
    added = ingest_feedback_to_queue(repo)
    assert added == 0
    from sovereign_slm.feedback import load_events

    pending = load_events(repo, ingested=False)
    assert len(pending) == 0
