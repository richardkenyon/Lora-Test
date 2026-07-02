from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field

from sovereign_slm.generator import to_mlx_chat
from sovereign_slm.prompts import OUTPUT_JSON_SCHEMA_HINT, SYSTEM_PROMPT
from sovereign_slm.schemas import Rubric, TrainingExample, TriageOutput


class FeedbackLabel(str, Enum):
    ACCEPT = "accept"
    REJECT = "reject"
    CORRECT = "correct"
    OOD = "ood"  # out-of-distribution — novel scenario


class ReviewStatus(str, Enum):
    APPROVED = "approved"
    PENDING_SECOND = "pending_second"
    DISPUTED = "disputed"


class FeedbackEvent(BaseModel):
    event_id: str
    timestamp: str
    run_id: str | None
    scenario: str
    model_output_raw: str
    model_output: TriageOutput | None = None
    label: FeedbackLabel
    corrected_output: TriageOutput | None = None
    reviewer_note: str = ""
    override_reason: str | None = None
    rubric: Rubric | None = None
    ingested: bool = False
    reviewer_id: str = "anonymous"
    review_status: ReviewStatus = ReviewStatus.APPROVED
    confirmed_by: str | None = None


def feedback_dir(repo_root: Path) -> Path:
    return repo_root / "data" / "feedback"


def events_path(repo_root: Path) -> Path:
    return feedback_dir(repo_root) / "events.jsonl"


def training_queue_path(repo_root: Path) -> Path:
    return feedback_dir(repo_root) / "training_queue.jsonl"


def append_event(repo_root: Path, event: FeedbackEvent) -> None:
    path = events_path(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(event.model_dump_json())
        handle.write("\n")


def load_events(repo_root: Path, *, ingested: bool | None = None) -> list[FeedbackEvent]:
    path = events_path(repo_root)
    if not path.exists():
        return []
    events: list[FeedbackEvent] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        event = FeedbackEvent.model_validate(json.loads(line))
        if ingested is None or event.ingested == ingested:
            events.append(event)
    return events


def new_event_id() -> str:
    return str(uuid.uuid4())


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def event_to_training_example(event: FeedbackEvent) -> TrainingExample | None:
    target = event.corrected_output or event.model_output
    if target is None:
        return None
    instruction = f"{SYSTEM_PROMPT}\n\nExpected JSON shape:\n{OUTPUT_JSON_SCHEMA_HINT}"
    rubric = event.rubric or Rubric(
        primary_ipp=target.primary_ipp,
        required_pathway=target.legislative_pathway,
        required_ipps=target.relevant_ipps,
    )
    return TrainingExample(
        instruction=instruction,
        input=event.scenario,
        output=target,
        rubric=rubric,
    )


def ingest_feedback_to_queue(
    repo_root: Path,
    *,
    ood_repeats: int = 1,
    dual_review: bool = False,
) -> int:
    """Move un-ingested accept/correct/OOD events into the training queue."""
    events = load_events(repo_root, ingested=False)
    queue_path = training_queue_path(repo_root)
    queue_path.parent.mkdir(parents=True, exist_ok=True)

    added = 0
    updated_events: list[FeedbackEvent] = []

    for event in events:
        if event.review_status == ReviewStatus.PENDING_SECOND:
            updated_events.append(event)
            continue
        if event.review_status == ReviewStatus.DISPUTED:
            event.ingested = True
            updated_events.append(event)
            continue
        if event.label in {FeedbackLabel.REJECT}:
            event.ingested = True
            updated_events.append(event)
            continue
        if event.label == FeedbackLabel.ACCEPT and event.model_output is None:
            event.ingested = True
            updated_events.append(event)
            continue

        example = event_to_training_example(event)
        if example is None:
            updated_events.append(event)
            continue

        repeats = ood_repeats if event.label == FeedbackLabel.OOD else 1
        with queue_path.open("a", encoding="utf-8") as handle:
            for _ in range(repeats):
                handle.write(to_mlx_chat(example).model_dump_json())
                handle.write("\n")

        event.ingested = True
        updated_events.append(event)
        added += repeats

    # Rewrite events file with ingested flags
    all_events = _load_all_events_raw(repo_root)
    ingested_ids = {e.event_id for e in updated_events if e.ingested}
    for raw in all_events:
        if raw.get("event_id") in ingested_ids:
            raw["ingested"] = True
    _write_all_events(repo_root, all_events)
    return added


def _load_all_events_raw(repo_root: Path) -> list[dict]:
    path = events_path(repo_root)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_all_events(repo_root: Path, rows: list[dict]) -> None:
    path = events_path(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row))
            handle.write("\n")


def clear_training_queue(repo_root: Path) -> None:
    path = training_queue_path(repo_root)
    if path.exists():
        path.unlink()
