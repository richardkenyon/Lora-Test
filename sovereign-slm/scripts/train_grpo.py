#!/usr/bin/env python3
"""CUDA GRPO training with rubric verifiable reward (Tacit RLVR stage).

Requires NVIDIA GPU + optional deps:
    pip install -e ".[cuda]"

Usage:
    python scripts/train_grpo.py --max-samples 50 --max-steps 30
"""

from __future__ import annotations

from pathlib import Path

import typer

from sovereign_slm.grpo_train import run_grpo_training

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    rubrics: Path = typer.Option(Path("data/rubrics.jsonl"), "--rubrics"),
    model: str = typer.Option("Qwen/Qwen3-1.7B", "--model"),
    output: Path = typer.Option(Path("outputs/grpo"), "--output"),
    max_samples: int = typer.Option(100, "--max-samples"),
    max_steps: int = typer.Option(50, "--max-steps"),
    num_generations: int = typer.Option(4, "--num-generations"),
) -> None:
    repo = _repo()
    rubrics_path = rubrics if rubrics.is_absolute() else repo / rubrics
    out_dir = output if output.is_absolute() else repo / output
    out_dir.mkdir(parents=True, exist_ok=True)

    typer.echo(f"GRPO training on {rubrics_path.name} with {model}…")
    try:
        saved = run_grpo_training(
            rubrics_path=rubrics_path,
            output_dir=out_dir,
            model_name=model,
            max_samples=max_samples,
            max_steps=max_steps,
            num_generations=num_generations,
        )
    except RuntimeError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc

    typer.echo(f"Saved adapter to {saved}")
    typer.echo("Convert or merge into MLX adapter path before local serve if needed.")


if __name__ == "__main__":
    app()
