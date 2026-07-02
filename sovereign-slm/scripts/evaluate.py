#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from sovereign_slm.scoring import load_rubric_rows, score_prediction
from sovereign_slm.inference import generate_triage, load_model
from sovereign_slm.registry import active_adapter_path
from sovereign_slm.schemas import Rubric, TriageOutput

app = typer.Typer(add_completion=False)
console = Console()


@app.command()
def main(
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    adapter: Path | None = typer.Option(None, "--adapter"),
    data: Path = typer.Option(Path("data/rubrics.jsonl"), "--data"),
    max_samples: int = typer.Option(50, "--max-samples"),
    max_tokens: int = typer.Option(512, "--max-tokens"),
    rag: bool = typer.Option(True, "--rag/--no-rag", help="Ground prompts in fetched legal corpus"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    data_path = data if data.is_absolute() else repo_root / data
    adapter_path = None
    if adapter is not None:
        adapter_path = adapter if adapter.is_absolute() else repo_root / adapter
    else:
        active = active_adapter_path(repo_root)
        if active.exists():
            adapter_path = active

    rows = load_rubric_rows(data_path)
    if max_samples > 0:
        rows = rows[:max_samples]
    if not rows:
        typer.echo(f"No rubric rows found in {data_path}")
        raise typer.Exit(code=1)

    model_obj, tokenizer = load_model(model, adapter_path)

    scores: list[float] = []
    title = "NZ Privacy Act Triage Evaluation"
    if rag:
        title += " (with legal RAG)"
    table = Table(title=title)
    table.add_column("Decision")
    table.add_column("Expected")
    table.add_column("IPPs")
    table.add_column("Score")

    for row in rows:
        result = generate_triage(
            model_obj,
            tokenizer,
            row["input"],
            max_tokens=max_tokens,
            use_rag=rag,
            repo_root=repo_root,
            rag_top_k=rag_top_k,
        )
        predicted = result.adjusted or result.parsed
        expected = TriageOutput.model_validate(row["expected"])
        rubric = Rubric.model_validate(row["rubric"])

        if predicted is None:
            scores.append(0.0)
            table.add_row("parse_error", expected.decision.value, "-", "0.00")
            continue

        scored = score_prediction(expected, predicted, rubric)
        score = float(scored["score"])
        scores.append(score)
        ipp_summary = ", ".join(predicted.relevant_ipps[:3]) or "-"
        table.add_row(predicted.decision.value, expected.decision.value, ipp_summary, f"{score:.2f}")

    avg = sum(scores) / len(scores) if scores else 0.0
    console.print(table)
    console.print(f"\nAverage rubric score: {avg:.3f} over {len(scores)} samples")

    out_dir = repo_root / "outputs" / "eval_runs"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / ("latest_rag.json" if rag else "latest.json")
    summary_path.write_text(
        json.dumps(
            {"average_score": avg, "samples": len(scores), "model": model, "rag": rag},
            indent=2,
        ),
        encoding="utf-8",
    )
    console.print(f"Saved summary to {summary_path}")


if __name__ == "__main__":
    app()
