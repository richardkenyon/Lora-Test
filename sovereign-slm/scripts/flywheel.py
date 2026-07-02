#!/usr/bin/env python3
"""Tacit-style flywheel: Deploy → Capture → Learn → Build → Verify → Promote."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from sovereign_slm.feedback import ingest_feedback_to_queue, load_events
from sovereign_slm.flywheel import load_flywheel_config, maybe_promote, run_train_cycle, status
from sovereign_slm.multi_review import confirm_correction, dispute_correction, list_pending_second
from sovereign_slm.registry import ensure_bootstrap_active, load_registry
from sovereign_slm.curriculum import apply_curriculum

app = typer.Typer(add_completion=False, no_args_is_help=True)
console = Console()


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command("status")
def status_cmd() -> None:
    """Show active model, pending feedback, and run history."""
    info = status(_repo())
    console.print("[bold]Flywheel status[/bold]")
    console.print(json.dumps(info, indent=2))


@app.command()
def ingest() -> None:
    """Convert logged feedback into the training queue."""
    repo = _repo()
    cfg = load_flywheel_config(repo)
    ood_repeats = int((cfg.get("curriculum") or {}).get("ood_repeats", 3))
    dual = bool((cfg.get("reviewer") or {}).get("dual_review", False))
    added = ingest_feedback_to_queue(repo, ood_repeats=ood_repeats, dual_review=dual)
    typer.echo(f"Ingested {added} feedback row(s) into training queue")


@app.command("train-cycle")
def train_cycle_cmd() -> None:
    """Ingest feedback → merge data → train candidate → evaluate → save report."""
    repo = _repo()
    ensure_bootstrap_active(repo)
    typer.echo("Starting flywheel train cycle…")
    run = run_train_cycle(repo)
    report_path = repo / "outputs" / "runs" / run.run_id / "eval_report.json"
    typer.echo(f"Candidate run: {run.run_id}")
    typer.echo(f"Test rubric avg: {run.metrics.test_rubric_avg:.3f}")
    typer.echo(f"Report: {report_path}")
    typer.echo("Run `flywheel promote --run-id ...` to activate if metrics pass gates")


@app.command()
def promote(
    run_id: str = typer.Option(..., "--run-id"),
    force: bool = typer.Option(False, "--force", help="Skip promotion gates"),
) -> None:
    """Promote a candidate run to active (copies adapter to outputs/adapters)."""
    from sovereign_slm.flywheel import promotion_status

    repo = _repo()
    if maybe_promote(repo, run_id, force=force):
        typer.echo(f"Promoted {run_id} to active")
    else:
        gates = promotion_status(repo, run_id)
        typer.echo(f"Promotion blocked for {run_id}:")
        typer.echo(json.dumps(gates, indent=2))
        raise typer.Exit(code=1)


@app.command("promotion-gates")
def promotion_gates_cmd(run_id: str = typer.Option(..., "--run-id")) -> None:
    """Show promotion gate results for a candidate run."""
    from sovereign_slm.flywheel import promotion_status

    typer.echo(json.dumps(promotion_status(_repo(), run_id), indent=2))


@app.command()
def history() -> None:
    """List registered model runs."""
    registry = load_registry(_repo())
    table = Table(title="Model runs")
    table.add_column("Run ID")
    table.add_column("Status")
    table.add_column("Test avg")
    table.add_column("Notes")
    for run_id, run in registry.runs.items():
        avg = f"{run.metrics.test_rubric_avg:.3f}" if run.metrics.test_rubric_avg is not None else "-"
        table.add_row(run_id, run.status, avg, run.notes[:60])
    console.print(table)


@app.command()
def pending() -> None:
    """Show feedback events not yet ingested."""
    events = load_events(_repo(), ingested=False)
    if not events:
        typer.echo("No pending feedback")
        return
    for event in events[-20:]:
        typer.echo(f"{event.event_id[:8]}… [{event.label.value}] {event.scenario[:80]}…")


@app.command()
def reliability(
    max_samples: int = typer.Option(10, "--max-samples"),
    draws: int = typer.Option(4, "--draws"),
) -> None:
    """Multi-sample variance check on the active adapter (Tacit-style reliability)."""
    from sovereign_slm.flywheel import evaluate_reliability, load_flywheel_config
    from sovereign_slm.registry import active_adapter_path

    repo = _repo()
    cfg = load_flywheel_config(repo)
    adapter = active_adapter_path(repo)
    result = evaluate_reliability(
        repo,
        adapter,
        repo / "data" / "rubrics.jsonl",
        model=cfg.get("base_model", "mlx-community/Qwen3-1.7B-4bit"),
        max_samples=max_samples,
        draws=draws,
    )
    typer.echo(json.dumps(result, indent=2))


reviews_app = typer.Typer(add_completion=False, help="Multi-reviewer workflow")
app.add_typer(reviews_app, name="reviews")


@reviews_app.command("list")
def reviews_list() -> None:
    """Show corrections awaiting second reviewer."""
    pending = list_pending_second(_repo())
    if not pending:
        typer.echo("No pending second reviews")
        return
    for event in pending:
        typer.echo(
            f"{event.event_id[:8]}… reviewer={event.reviewer_id} "
            f"{event.scenario[:70]}…"
        )


@reviews_app.command("confirm")
def reviews_confirm(
    event_id: str = typer.Argument(..., help="Full or prefix of event_id"),
    reviewer: str = typer.Option(..., "--reviewer", help="Second reviewer ID"),
) -> None:
    repo = _repo()
    matches = [e for e in list_pending_second(repo) if e.event_id.startswith(event_id)]
    if len(matches) != 1:
        typer.echo(f"Expected 1 match for {event_id!r}, found {len(matches)}")
        raise typer.Exit(code=1)
    confirm_correction(repo, matches[0].event_id, reviewer)
    typer.echo(f"Confirmed {matches[0].event_id[:8]}… by {reviewer}")


@reviews_app.command("dispute")
def reviews_dispute(
    event_id: str = typer.Argument(...),
    reviewer: str = typer.Option(..., "--reviewer"),
    note: str = typer.Option("", "--note"),
) -> None:
    repo = _repo()
    matches = [e for e in list_pending_second(repo) if e.event_id.startswith(event_id)]
    if len(matches) != 1:
        typer.echo(f"Expected 1 match for {event_id!r}, found {len(matches)}")
        raise typer.Exit(code=1)
    dispute_correction(repo, matches[0].event_id, reviewer, note=note)
    typer.echo(f"Disputed {matches[0].event_id[:8]}…")


@app.command()
def curriculum() -> None:
    """Show OOD adaptive curriculum plan (applied automatically in train-cycle)."""
    repo = _repo()
    plan = apply_curriculum(repo, load_flywheel_config(repo))
    typer.echo(json.dumps(plan.__dict__, indent=2, default=str))


if __name__ == "__main__":
    app()
