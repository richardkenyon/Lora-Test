#!/usr/bin/env python3
"""RLVR-lite: best-of-N sampling ranked by rubric reward.

MLX-LM has no native GRPO; this collects high-reward completions for the
next SFT flywheel cycle (ReST-style rejection sampling).

Usage:
    python scripts/rlvr_collect.py --draws 4 --min-reward 0.85
    python scripts/flywheel.py ingest   # merges officer feedback queue
    python scripts/flywheel.py train-cycle
"""

from __future__ import annotations

import json
from pathlib import Path

import typer

from sovereign_slm.registry import active_adapter_path, ensure_bootstrap_active
from sovereign_slm.rlvr import collect_best_of_n, summarize_collection, write_rlvr_training_queue

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    rubrics: Path = typer.Option(Path("data/rubrics.jsonl"), "--rubrics"),
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    adapter: Path | None = typer.Option(None, "--adapter"),
    draws: int = typer.Option(4, "--draws", help="Samples per prompt"),
    temperature: float = typer.Option(0.7, "--temperature"),
    min_reward: float = typer.Option(0.85, "--min-reward"),
    max_samples: int = typer.Option(30, "--max-samples"),
    rag: bool = typer.Option(True, "--rag/--no-rag"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
    queue: Path | None = typer.Option(None, "--queue", help="Output JSONL (default: data/feedback/rlvr_queue.jsonl)"),
) -> None:
    repo = _repo()
    ensure_bootstrap_active(repo)

    rubrics_path = rubrics if rubrics.is_absolute() else repo / rubrics
    if adapter is None:
        adapter_path = active_adapter_path(repo)
    else:
        adapter_path = adapter if adapter.is_absolute() else repo / adapter

    typer.echo(f"Collecting best-of-{draws} (min reward {min_reward}) from {rubrics_path.name}…")

    winners = collect_best_of_n(
        repo,
        rubrics_path,
        model=model,
        adapter_path=adapter_path,
        draws=draws,
        temperature=temperature,
        min_reward=min_reward,
        max_samples=max_samples,
        use_rag=rag,
        rag_top_k=rag_top_k,
    )

    summary = summarize_collection(winners, draws=draws, min_reward=min_reward)
    typer.echo(json.dumps(summary, indent=2))

    if not winners:
        typer.echo("No samples met min_reward — try lowering --min-reward or increasing --draws")
        raise typer.Exit(code=1)

    out = write_rlvr_training_queue(repo, winners, queue if queue is None else (queue if queue.is_absolute() else repo / queue))
    typer.echo(f"Appended {len(winners)} row(s) to {out}")
    typer.echo("Merge rlvr_queue into flywheel train data or copy rows into training_queue before train-cycle.")


if __name__ == "__main__":
    app()
