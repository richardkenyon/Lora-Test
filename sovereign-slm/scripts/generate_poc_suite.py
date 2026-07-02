#!/usr/bin/env python3
"""Generate comprehensive POC synthetic data pack."""

from __future__ import annotations

import json
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    seed: int = typer.Option(42, "--seed"),
    mutate_rate: float = typer.Option(0.35, "--mutate-rate"),
    extra_mutations: int = typer.Option(200, "--extra-mutations", help="Additional mutated rows for volume"),
    no_catalog: bool = typer.Option(False, "--no-catalog", help="POC suite only (skip base catalog)"),
    no_poc: bool = typer.Option(False, "--no-poc-suite"),
    append_queue: bool = typer.Option(False, "--append-queue", help="Append train_augment to flywheel training queue"),
    queue_limit: int = typer.Option(0, "--queue-limit", help="0 = all augment rows"),
) -> None:
    from sovereign_slm.poc_dataset import generate_poc_dataset, poc_synthetic_dir, append_poc_train_to_queue

    repo = _repo()
    report = generate_poc_dataset(
        repo,
        seed=seed,
        mutate_rate=mutate_rate,
        include_catalog=not no_catalog,
        include_poc_suite=not no_poc,
        extra_mutations=extra_mutations,
    )
    typer.echo(json.dumps(report, indent=2))

    if report.get("novel_isolation_violations"):
        for msg in report["novel_isolation_violations"]:
            typer.echo(f"VIOLATION: {msg}")
        raise typer.Exit(code=1)

    out = poc_synthetic_dir(repo)
    typer.echo(f"\nWrote POC pack to {out}")
    typer.echo("  train_augment.jsonl — MLX SFT rows (catalog + POC + mutations)")
    typer.echo("  rubrics_augment.jsonl — gold eval rubrics")
    typer.echo("  rubrics_frontier_collect.jsonl — frontier teacher source")

    if append_queue:
        n = append_poc_train_to_queue(repo, limit=queue_limit)
        typer.echo(f"Appended {n} row(s) to data/feedback/training_queue.jsonl")


if __name__ == "__main__":
    app()
