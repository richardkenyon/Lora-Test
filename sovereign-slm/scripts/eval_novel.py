#!/usr/bin/env python3
"""Evaluate the model on novel held-out OPC cases — never used for training."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from sovereign_slm.eval_case_sets import novel_eval_cases_path, verify_novel_eval_isolation
from sovereign_slm.novel_eval_cases import build_novel_eval_cases, export_novel_eval_cases

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def export(
    output: Path = typer.Option(Path("data/novel_eval_cases.jsonl"), "--output", "-o"),
) -> None:
    """Write data/novel_eval_cases.jsonl from curated definitions."""
    repo = _repo()
    path = output if output.is_absolute() else repo / output
    export_novel_eval_cases(path)
    typer.echo(f"Wrote {path} ({len(build_novel_eval_cases())} cases, eval-only)")


@app.command()
def summary() -> None:
    cases = build_novel_eval_cases()
    pos = sum(1 for c in cases if c.polarity == "positive")
    neg = sum(1 for c in cases if c.polarity == "negative")
    typer.echo(f"Novel eval cases: {len(cases)} (positive {pos}, negative {neg})")
    typer.echo(f"Path: {novel_eval_cases_path(_repo())}")
    typer.echo("Training isolation: eval-only — do not ingest into train/flywheel/holdout")


@app.command()
def check_isolation() -> None:
    """Fail if novel eval inputs appear in training JSONL files."""
    violations = verify_novel_eval_isolation(_repo())
    if violations:
        for msg in violations:
            typer.echo(f"VIOLATION: {msg}")
        raise typer.Exit(code=1)
    typer.echo("OK — novel eval set is isolated from training files")


@app.command()
def run(
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    adapter: Path | None = typer.Option(None, "--adapter"),
    max_samples: int = typer.Option(0, "--max-samples", help="0 = all novel cases"),
    max_tokens: int = typer.Option(512, "--max-tokens"),
    rag: bool = typer.Option(True, "--rag/--no-rag"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
) -> None:
    """Run rubric eval on novel_eval_cases.jsonl only."""
    from rich.console import Console
    from rich.table import Table

    from sovereign_slm.inference import generate_triage, load_model
    from sovereign_slm.schemas import Rubric, TriageOutput
    from sovereign_slm.scoring import load_rubric_rows, score_prediction

    repo = _repo()
    data_path = novel_eval_cases_path(repo)
    if not data_path.exists():
        export_novel_eval_cases(data_path)

    violations = verify_novel_eval_isolation(repo)
    if violations:
        typer.echo("Training isolation check failed:")
        for msg in violations:
            typer.echo(f"  - {msg}")
        raise typer.Exit(code=1)

    rows = load_rubric_rows(data_path)
    if max_samples > 0:
        rows = rows[:max_samples]
    if not rows:
        typer.echo("No novel eval rows found")
        raise typer.Exit(code=1)

    adapter_path = None
    if adapter is not None:
        adapter_path = adapter if adapter.is_absolute() else repo / adapter
    else:
        from sovereign_slm.registry import active_adapter_path

        active = active_adapter_path(repo)
        if active.exists():
            adapter_path = active

    model_obj, tokenizer = load_model(model, adapter_path)
    console = Console()
    table = Table(title="Novel eval (held-out — not in training)")
    table.add_column("Case")
    table.add_column("Predicted")
    table.add_column("Expected")
    table.add_column("Score")

    scores: list[float] = []
    for row in rows:
        result = generate_triage(
            model_obj,
            tokenizer,
            row["input"],
            max_tokens=max_tokens,
            use_rag=rag,
            repo_root=repo,
            rag_top_k=rag_top_k,
        )
        predicted = result.adjusted or result.parsed
        expected = TriageOutput.model_validate(row["expected"])
        rubric = Rubric.model_validate(row["rubric"])
        case_id = row.get("case_id", "?")
        if predicted is None:
            scores.append(0.0)
            table.add_row(case_id, "parse_error", expected.decision.value, "0.00")
            continue
        scored = score_prediction(expected, predicted, rubric)
        score = float(scored["score"])
        scores.append(score)
        table.add_row(case_id, predicted.decision.value, expected.decision.value, f"{score:.2f}")

    avg = sum(scores) / len(scores) if scores else 0.0
    console.print(table)
    console.print(f"\nNovel eval average: {avg:.3f} over {len(scores)} cases")

    out_dir = repo / "outputs" / "eval_runs"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "latest_novel.json"
    summary_path.write_text(
        json.dumps(
            {
                "average_score": avg,
                "samples": len(scores),
                "model": model,
                "rag": rag,
                "eval_set": "novel",
                "eval_only": True,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    console.print(f"Saved {summary_path}")


if __name__ == "__main__":
    app()
