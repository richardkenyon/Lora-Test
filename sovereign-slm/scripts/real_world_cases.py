#!/usr/bin/env python3
"""Export or import OPC-derived real-world cases into eval holdout."""

from __future__ import annotations

from pathlib import Path

import typer

from sovereign_slm.real_world_cases import export_real_world_cases, real_world_cases_path

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def export(
    output: Path = typer.Option(Path("data/real_world_cases.jsonl"), "--output", "-o"),
) -> None:
    """Write data/real_world_cases.jsonl from curated OPC case definitions."""
    repo = _repo()
    path = output if output.is_absolute() else repo / output
    export_real_world_cases(path)
    typer.echo(f"Wrote {path}")


@app.command()
def import_holdout(
    source: Path = typer.Option(Path("data/real_world_cases.jsonl"), "--source", "-s"),
    target: Path = typer.Option(Path("data/feedback/holdout.jsonl"), "--target", "-t"),
    dedupe: bool = typer.Option(True, "--dedupe/--no-dedupe"),
) -> None:
    """Merge real-world cases into officer holdout (promotion eval — not SFT).

    Novel eval cases must use scripts/eval_novel.py — they are blocked from holdout import.
    """
    import json

    from sovereign_slm.eval_case_sets import assert_eval_only_source_allowed
    from sovereign_slm.replay import load_replay_cases

    repo = _repo()
    src = source if source.is_absolute() else repo / source
    dst = target if target.is_absolute() else repo / target

    try:
        assert_eval_only_source_allowed(src, target=dst)
    except ValueError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if not src.exists():
        export_real_world_cases(src)
        typer.echo(f"Generated {src} first")

    incoming = load_replay_cases(src)
    existing_ids: set[str] = set()
    if dst.exists() and dedupe:
        existing_ids = {case.case_id for case in load_replay_cases(dst)}

    added = 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("a", encoding="utf-8") as handle:
        for case in incoming:
            if dedupe and case.case_id in existing_ids:
                continue
            row = {
                "case_id": case.case_id,
                "input": case.input,
                "expected": case.expected.model_dump(),
                "rubric": case.rubric.model_dump(),
                "notes": case.notes,
            }
            if case.actual_decision is not None:
                row["actual_decision"] = case.actual_decision.value
            handle.write(json.dumps(row))
            handle.write("\n")
            added += 1

    typer.echo(f"Imported {added} case(s) into {dst}")


@app.command()
def summary() -> None:
    """Print case counts and polarity balance."""
    from sovereign_slm.real_world_cases import build_real_world_cases, polarity_counts

    cases = build_real_world_cases()
    counts = polarity_counts(cases)
    typer.echo(f"Real-world cases: {len(cases)}")
    typer.echo(f"  positive: {counts['positive']}")
    typer.echo(f"  negative: {counts['negative']}")
    typer.echo(f"On disk: {real_world_cases_path(_repo())}")


if __name__ == "__main__":
    app()
