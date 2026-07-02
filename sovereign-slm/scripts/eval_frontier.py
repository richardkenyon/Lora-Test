#!/usr/bin/env python3
"""Evaluate frontier LLM on same rubrics as local MLX (reuses cyber-agent .env)."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def status() -> None:
    """Show frontier provider config (no secrets)."""
    from sovereign_slm.frontier_config import FrontierSettings, bootstrap_frontier_env

    repo = _repo()
    loaded = bootstrap_frontier_env(repo)
    settings = FrontierSettings.from_env(repo)
    typer.echo(json.dumps({"env_files_loaded": loaded, **settings.status()}, indent=2))
    if not settings.is_configured:
        typer.echo("\nNot configured — reuse cyber-agent/.env (see docs/frontier-baseline.md)")
        raise typer.Exit(code=1)


@app.command()
def run(
    data: Path = typer.Option(Path("data/novel_eval_cases.jsonl"), "--data", "-d"),
    max_samples: int = typer.Option(0, "--max-samples", help="0 = all rows"),
    model: str | None = typer.Option(None, "--model", help="Override LLM_MODEL / Azure deployment"),
    rag: bool = typer.Option(True, "--rag/--no-rag"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
    output: Path | None = typer.Option(None, "--output", "-o"),
) -> None:
    """Run rubric eval via frontier API (Azure OpenAI / Anthropic / OpenAI / Ollama)."""
    from sovereign_slm.frontier_client import FrontierClientError
    from sovereign_slm.frontier_eval import run_frontier_rubric_eval

    repo = _repo()
    data_path = data if data.is_absolute() else repo / data

    try:
        summary = run_frontier_rubric_eval(
            repo,
            data_path,
            max_samples=max_samples,
            use_rag=rag,
            rag_top_k=rag_top_k,
            model=model,
        )
    except FrontierClientError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc

    console = Console()
    table = Table(title=f"Frontier eval — {summary['provider']} / {summary['model']}")
    table.add_column("Case")
    table.add_column("Predicted")
    table.add_column("Expected")
    table.add_column("Score")
    for row in summary.get("per_case", []):
        predicted = row.get("predicted") or "parse_error"
        table.add_row(row["case_id"], predicted, row["expected"], f"{row['score']:.2f}")

    console.print(table)
    console.print(
        f"\nFrontier average: {summary['average_score']:.3f} | "
        f"decision match: {summary['decision_match_rate']:.3f} | "
        f"latency avg: {summary['latency_ms_avg']:.0f}ms"
    )

    out_dir = repo / "outputs" / "eval_runs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = output if output else out_dir / "latest_frontier.json"
    if not out_path.is_absolute():
        out_path = repo / out_path
    save = {k: v for k, v in summary.items() if k != "per_case"}
    save["data"] = str(data_path.relative_to(repo) if data_path.is_relative_to(repo) else data_path)
    out_path.write_text(json.dumps(save, indent=2), encoding="utf-8")
    console.print(f"Saved {out_path}")


if __name__ == "__main__":
    app()
