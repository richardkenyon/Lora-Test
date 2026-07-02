#!/usr/bin/env python3
"""Collect frontier-teacher RLVR rows for local MLX SFT (distillation).

Uses cyber-agent .env (Azure OpenAI / Anthropic / OpenAI).

Usage:
    python scripts/generate_poc_suite.py
    python scripts/rlvr_collect_frontier.py --rubrics data/poc_synthetic/rubrics_frontier_collect.jsonl
    python scripts/flywheel.py train-cycle
"""

from __future__ import annotations

import json
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    rubrics: Path = typer.Option(
        Path("data/poc_synthetic/rubrics_frontier_collect.jsonl"),
        "--rubrics",
        "-r",
    ),
    max_samples: int = typer.Option(0, "--max-samples", help="0 = all rows"),
    min_reward: float = typer.Option(0.85, "--min-reward"),
    model: str | None = typer.Option(None, "--model"),
    rag: bool = typer.Option(True, "--rag/--no-rag"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
    gold_on_parse_fail: bool = typer.Option(
        True,
        "--gold-on-parse-fail/--no-gold-on-parse-fail",
        help="Use rubric gold label when frontier returns unparseable JSON",
    ),
    queue: Path | None = typer.Option(None, "--queue"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Report only; do not write queue"),
) -> None:
    from sovereign_slm.frontier_client import FrontierClientError
    from sovereign_slm.frontier_rlvr import (
        collect_frontier_teacher,
        summarize_frontier_collection,
        write_frontier_rlvr_queue,
    )
    from sovereign_slm.poc_dataset import poc_synthetic_dir

    repo = _repo()
    rubrics_path = rubrics if rubrics.is_absolute() else repo / rubrics
    if not rubrics_path.exists():
        fallback = poc_synthetic_dir(repo) / "rubrics_frontier_collect.jsonl"
        if fallback.exists():
            rubrics_path = fallback
        else:
            typer.echo(f"Missing rubrics: {rubrics_path}")
            typer.echo("Run: python scripts/generate_poc_suite.py")
            raise typer.Exit(code=1)

    typer.echo(f"Frontier teacher collect from {rubrics_path.name} (min_reward={min_reward})…")

    try:
        collected = collect_frontier_teacher(
            repo,
            rubrics_path,
            max_samples=max_samples,
            min_reward=min_reward,
            use_rag=rag,
            rag_top_k=rag_top_k,
            model=model,
            gold_fallback=gold_on_parse_fail,
        )
    except FrontierClientError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc

    summary = summarize_frontier_collection(collected)
    typer.echo(json.dumps(summary, indent=2))

    if not collected:
        typer.echo("No rows collected — lower --min-reward or check frontier status")
        raise typer.Exit(code=1)

    if dry_run:
        typer.echo("Dry run — queue not written")
        return

    out = write_frontier_rlvr_queue(
        repo,
        collected,
        None if queue is None else (queue if queue.is_absolute() else repo / queue),
    )
    typer.echo(f"Wrote {len(collected)} row(s) to {out}")
    typer.echo("Next: python scripts/flywheel.py train-cycle")


if __name__ == "__main__":
    app()
