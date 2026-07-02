#!/usr/bin/env python3
"""Import validated replay cases into data/feedback/holdout.jsonl."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from sovereign_slm.eval_case_sets import assert_eval_only_source_allowed
from sovereign_slm.replay import load_replay_cases

app = typer.Typer(add_completion=False)
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    source: Path = typer.Argument(..., help="JSONL file to import"),
    target: Path = typer.Option(Path("data/feedback/holdout.jsonl"), "--target"),
    dedupe: bool = typer.Option(True, "--dedupe/--no-dedupe"),
) -> None:
    repo = _repo()
    src = source if source.is_absolute() else repo / source
    dst = target if target.is_absolute() else repo / target

    try:
        assert_eval_only_source_allowed(src, target=dst)
    except ValueError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc

    incoming = load_replay_cases(src)
    existing_ids: set[str] = set()
    existing_lines: list[str] = []
    if dst.exists() and dedupe:
        for case in load_replay_cases(dst):
            existing_ids.add(case.case_id)
        existing_lines = [line for line in dst.read_text(encoding="utf-8").splitlines() if line.strip()]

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

    typer.echo(f"Imported {added} case(s) into {dst} ({len(existing_lines) + added} total rows)")


if __name__ == "__main__":
    app()
