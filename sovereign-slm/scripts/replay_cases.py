#!/usr/bin/env python3
"""Batch replay of redacted agency cases with counterfactual regret summary.

Each JSONL row matches rubrics.jsonl plus optional fields:
  case_id, actual_decision (what the agency did), notes

Usage:
    python scripts/replay_cases.py data/feedback/holdout.jsonl
    python scripts/replay_cases.py data/rubrics.jsonl --max-samples 20 --report outputs/replay/report.json
"""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from sovereign_slm.inference import generate_triage, load_model
from sovereign_slm.registry import active_adapter_path, ensure_bootstrap_active, load_registry
from sovereign_slm.replay import (
    load_replay_cases,
    outcome_from_prediction,
    summarize_outcomes,
    write_replay_report,
)

app = typer.Typer(add_completion=False)
console = Console()


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    cases: Path = typer.Argument(..., help="JSONL file (rubrics format + optional actual_decision)"),
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    adapter: Path | None = typer.Option(None, "--adapter"),
    max_samples: int = typer.Option(50, "--max-samples"),
    rag: bool = typer.Option(True, "--rag/--no-rag"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
    report: Path | None = typer.Option(None, "--report", help="Write JSON report path"),
) -> None:
    repo = _repo()
    ensure_bootstrap_active(repo)
    cases_path = cases if cases.is_absolute() else repo / cases

    if not cases_path.exists():
        typer.echo(f"Cases file not found: {cases_path}")
        raise typer.Exit(code=1)

    loaded = load_replay_cases(cases_path)[:max_samples]
    if not loaded:
        typer.echo("No cases loaded.")
        raise typer.Exit(code=1)

    if adapter is None:
        adapter_path = active_adapter_path(repo)
    else:
        adapter_path = adapter if adapter.is_absolute() else repo / adapter

    registry = load_registry(repo)
    console.print(f"[bold]Replay pilot[/bold] — {len(loaded)} case(s), active run: {registry.active_run_id or 'default'}")

    model_obj, tokenizer = load_model(model, adapter_path)
    outcomes = []

    for case in loaded:
        result = generate_triage(
            model_obj,
            tokenizer,
            case.input,
            use_rag=rag,
            repo_root=repo,
            rag_top_k=rag_top_k,
        )
        predicted = result.adjusted or result.parsed
        outcomes.append(
            outcome_from_prediction(case, predicted=predicted, raw=result.raw)
        )

    summary = summarize_outcomes(outcomes)
    console.print(json.dumps(summary, indent=2))

    table = Table(title="Replay outcomes")
    table.add_column("Case")
    table.add_column("Score")
    table.add_column("Predicted")
    table.add_column("Expected")
    table.add_column("Actual")
    table.add_column("Regret")

    for o in outcomes:
        table.add_row(
            o.case_id,
            f"{o.rubric_score:.2f}",
            o.predicted.decision.value if o.predicted else "—",
            o.expected_decision.value,
            o.actual_decision.value if o.actual_decision else "—",
            o.regret or "—",
        )
    console.print(table)

    report_path = report if report and report.is_absolute() else (repo / report if report else repo / "outputs" / "replay" / "report.json")
    write_replay_report(report_path, outcomes, summary)
    typer.echo(f"Report: {report_path}")


if __name__ == "__main__":
    app()
