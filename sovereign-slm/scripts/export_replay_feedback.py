#!/usr/bin/env python3
"""Export replay report gaps as suggested feedback events for officer review."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from sovereign_slm.feedback import FeedbackLabel
from sovereign_slm.review import build_feedback_event, log_feedback_event

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    report: Path = typer.Argument(..., help="Replay report JSON from replay_cases.py"),
    regret_filter: str = typer.Option(
        "model_missed_officer_gold,agency_gap_vs_rubric_gold,divergent",
        "--regret",
        help="Comma-separated regret labels to export",
    ),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    repo = _repo()
    report_path = report if report.is_absolute() else repo / report
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    allowed = {label.strip() for label in regret_filter.split(",") if label.strip()}

    exported = 0
    for row in payload.get("outcomes", []):
        regret = row.get("regret")
        if regret not in allowed:
            continue
        scenario = row.get("input") or ""
        note = f"auto-export from replay ({regret}) case={row.get('case_id')}"
        event = build_feedback_event(
            scenario=scenario,
            model_output_raw="",
            model_output=None,
            label=FeedbackLabel.OOD if regret == "agency_gap_vs_rubric_gold" else FeedbackLabel.REJECT,
            reviewer_note=note,
            override_reason="out_of_distribution_scenario" if regret == "agency_gap_vs_rubric_gold" else "model_wrong_decision",
        )
        if dry_run:
            typer.echo(f"[dry-run] {row.get('case_id')} → {event.label.value} ({regret})")
        else:
            log_feedback_event(repo, event)
        exported += 1

    typer.echo(f"{'Would export' if dry_run else 'Exported'} {exported} feedback suggestion(s)")


if __name__ == "__main__":
    app()
