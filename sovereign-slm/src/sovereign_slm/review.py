"""Officer review logging — shared by serve.py CLI and Streamlit demo."""

from __future__ import annotations

from pathlib import Path

from sovereign_slm.decision_support import OverrideReason
from sovereign_slm.feedback import FeedbackEvent, FeedbackLabel, append_event, new_event_id, now_iso
from sovereign_slm.feedback import FeedbackLabel
from sovereign_slm.multi_review import initial_review_status
from sovereign_slm.parsing import extract_json, parse_triage_output
from sovereign_slm.schemas import Rubric, TriageOutput


def build_feedback_event(
    *,
    scenario: str,
    model_output_raw: str,
    model_output: TriageOutput | None,
    label: FeedbackLabel,
    run_id: str | None = None,
    corrected_output: TriageOutput | None = None,
    reviewer_note: str = "",
    override_reason: str | None = None,
    rubric: Rubric | None = None,
    reviewer_id: str = "anonymous",
    dual_review: bool = False,
) -> FeedbackEvent:
    return FeedbackEvent(
        event_id=new_event_id(),
        timestamp=now_iso(),
        run_id=run_id,
        scenario=scenario,
        model_output_raw=model_output_raw,
        model_output=model_output,
        label=label,
        corrected_output=corrected_output,
        reviewer_note=reviewer_note,
        override_reason=override_reason,
        rubric=rubric,
        reviewer_id=reviewer_id,
        review_status=initial_review_status(label, dual_review=dual_review),
    )


def log_feedback_event(repo_root: Path, event: FeedbackEvent) -> None:
    append_event(repo_root, event)


def parse_corrected_json(text: str) -> TriageOutput | None:
    payload = extract_json(text)
    return parse_triage_output(payload)


def override_reason_options() -> list[str]:
    return [reason.value for reason in OverrideReason]


def capture_feedback_cli(
    repo_root: Path,
    scenario: str,
    raw: str,
    parsed: TriageOutput | None,
    run_id: str | None,
    *,
    dual_review: bool = False,
) -> bool:
    """Interactive CLI capture (serve.py). Returns True if an event was logged."""
    import typer

    typer.echo("\nLog this interaction for the flywheel?")
    typer.echo("  [y] accept  [n] reject  [e] correct  [o] OOD (novel scenario)  [s] skip")
    choice = typer.prompt("Choice", default="s").strip().lower()

    if choice == "s":
        return False

    label = FeedbackLabel.ACCEPT
    corrected: TriageOutput | None = None

    if choice == "n":
        label = FeedbackLabel.REJECT
    elif choice == "o":
        label = FeedbackLabel.OOD
    elif choice == "e":
        label = FeedbackLabel.CORRECT
        corrected_json = typer.prompt("Paste corrected JSON")
        corrected = parse_corrected_json(corrected_json)
        if corrected is None:
            typer.echo("Could not parse corrected JSON — event not logged")
            return False
    elif choice != "y":
        typer.echo("Unknown choice — skipping log")
        return False

    reviewer_id = typer.prompt("Reviewer ID", default="anonymous").strip() or "anonymous"

    note = ""
    override_reason: str | None = None
    if choice in {"n", "e", "o"}:
        note = typer.prompt("Reviewer note (optional)", default="")
        if choice in {"n", "e"}:
            typer.echo("Override reason (optional):")
            for i, reason in enumerate(OverrideReason, start=1):
                typer.echo(f"  {i}. {reason.value}")
            raw_reason = typer.prompt("Reason # or text (optional)", default="").strip()
            if raw_reason.isdigit():
                idx = int(raw_reason) - 1
                reasons = list(OverrideReason)
                if 0 <= idx < len(reasons):
                    override_reason = reasons[idx].value
            elif raw_reason:
                override_reason = raw_reason

    if label == FeedbackLabel.OOD and corrected is None and parsed is not None:
        typer.echo("OOD logged with model output as provisional gold (correct later if needed).")

    event = build_feedback_event(
        scenario=scenario,
        model_output_raw=raw,
        model_output=parsed,
        label=label,
        run_id=run_id,
        corrected_output=corrected,
        reviewer_note=note,
        override_reason=override_reason,
        reviewer_id=reviewer_id,
        dual_review=dual_review,
    )
    log_feedback_event(repo_root, event)
    if event.review_status.value == "pending_second":
        typer.echo("Logged — awaiting second reviewer (`flywheel reviews confirm`)")
    else:
        typer.echo("Logged to data/feedback/events.jsonl")
    return True
