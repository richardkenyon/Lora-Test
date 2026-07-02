"""Multi-reviewer workflow — dual confirm on corrections before flywheel ingest."""

from __future__ import annotations

import json
from pathlib import Path

from sovereign_slm.feedback import FeedbackEvent, FeedbackLabel, ReviewStatus, events_path, load_events


def initial_review_status(label: FeedbackLabel, *, dual_review: bool) -> ReviewStatus:
    if dual_review and label == FeedbackLabel.CORRECT:
        return ReviewStatus.PENDING_SECOND
    return ReviewStatus.APPROVED


def load_event_by_id(repo_root: Path, event_id: str) -> FeedbackEvent | None:
    for event in load_events(repo_root):
        if event.event_id == event_id:
            return event
    return None


def confirm_correction(
    repo_root: Path,
    event_id: str,
    confirming_reviewer_id: str,
) -> FeedbackEvent:
    """Second reviewer approves a correction (dual-review policy)."""
    rows = _load_raw(repo_root)
    target: dict | None = None
    for row in rows:
        if row.get("event_id") == event_id:
            target = row
            break
    if target is None:
        raise KeyError(event_id)

    status = target.get("review_status", ReviewStatus.APPROVED.value)
    if status != ReviewStatus.PENDING_SECOND.value:
        raise ValueError(f"Event {event_id} is not awaiting second review (status={status})")

    original = target.get("reviewer_id") or "anonymous"
    if confirming_reviewer_id == original:
        raise ValueError("Second reviewer must differ from the original reviewer")

    target["review_status"] = ReviewStatus.APPROVED.value
    target["confirmed_by"] = confirming_reviewer_id
    _write_raw(repo_root, rows)
    return FeedbackEvent.model_validate(target)


def dispute_correction(
    repo_root: Path,
    event_id: str,
    disputing_reviewer_id: str,
    note: str = "",
) -> FeedbackEvent:
    rows = _load_raw(repo_root)
    target: dict | None = None
    for row in rows:
        if row.get("event_id") == event_id:
            target = row
            break
    if target is None:
        raise KeyError(event_id)

    target["review_status"] = ReviewStatus.DISPUTED.value
    target["confirmed_by"] = disputing_reviewer_id
    if note:
        existing = target.get("reviewer_note") or ""
        target["reviewer_note"] = f"{existing} | dispute: {note}".strip(" |")
    _write_raw(repo_root, rows)
    return FeedbackEvent.model_validate(target)


def list_pending_second(repo_root: Path) -> list[FeedbackEvent]:
    out: list[FeedbackEvent] = []
    for row in _load_raw(repo_root):
        if row.get("review_status") == ReviewStatus.PENDING_SECOND.value and not row.get("ingested"):
            out.append(FeedbackEvent.model_validate(row))
    return out


def _load_raw(repo_root: Path) -> list[dict]:
    path = events_path(repo_root)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_raw(repo_root: Path, rows: list[dict]) -> None:
    path = events_path(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row))
            handle.write("\n")
