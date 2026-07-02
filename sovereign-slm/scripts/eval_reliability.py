#!/usr/bin/env python3
"""pass@k and worst-of-k reliability evaluation."""

from __future__ import annotations

import json
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    rubrics: Path = typer.Option(Path("data/rubrics.jsonl"), "--rubrics", "-r"),
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    adapter: Path | None = typer.Option(None, "--adapter"),
    max_samples: int = typer.Option(10, "--max-samples"),
    k: int = typer.Option(4, "--k", help="Samples per scenario for pass@k / worst-of-k"),
    temperature: float = typer.Option(0.7, "--temperature"),
    pass_threshold: float = typer.Option(0.90, "--pass-threshold"),
    rag: bool = typer.Option(True, "--rag/--no-rag"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
    output: Path | None = typer.Option(None, "--output", "-o"),
) -> None:
    """Run Tacit-style reliability metrics on a rubric JSONL file."""
    from sovereign_slm.eval_reliability import run_reliability_eval
    from sovereign_slm.flywheel import load_flywheel_config
    from sovereign_slm.registry import active_adapter_path

    repo = _repo()
    cfg = load_flywheel_config(repo)
    rubrics_path = rubrics if rubrics.is_absolute() else repo / rubrics
    adapter_path = None
    if adapter is not None:
        adapter_path = adapter if adapter.is_absolute() else repo / adapter
    else:
        active = active_adapter_path(repo)
        if active.exists():
            adapter_path = active

    result = run_reliability_eval(
        repo,
        adapter_path,
        rubrics_path,
        model=model or cfg.get("base_model", "mlx-community/Qwen3-1.7B-4bit"),
        max_samples=max_samples,
        k=k,
        temperature=temperature,
        pass_threshold=pass_threshold,
        use_rag=rag,
        rag_top_k=rag_top_k,
    )
    typer.echo(json.dumps(result, indent=2))

    out_dir = repo / "outputs" / "eval_runs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = output if output else out_dir / "latest_reliability.json"
    if not out_path.is_absolute():
        out_path = repo / out_path
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    typer.echo(f"Saved {out_path}")


if __name__ == "__main__":
    app()
