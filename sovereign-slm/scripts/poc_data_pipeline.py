#!/usr/bin/env python3
"""End-to-end POC data pipeline: synthetic pack → frontier teacher → flywheel queue."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


def _run(script: str, *args: str) -> int:
    cmd = [sys.executable, str(_repo() / "scripts" / script), *args]
    typer.echo(f"$ {' '.join(cmd)}")
    return subprocess.call(cmd, cwd=_repo())


@app.command()
def run(
    skip_frontier: bool = typer.Option(False, "--skip-frontier"),
    frontier_max: int = typer.Option(0, "--frontier-max", help="0 = all frontier rubric rows"),
    min_reward: float = typer.Option(0.85, "--min-reward"),
    extra_mutations: int = typer.Option(200, "--extra-mutations"),
    append_base_queue: bool = typer.Option(True, "--append-base-queue/--no-append-base-queue"),
) -> None:
    """Generate POC synthetic data and optionally collect frontier teacher rows."""
    steps_failed = 0

    code = _run(
        "generate_poc_suite.py",
        "--extra-mutations",
        str(extra_mutations),
        *(["--append-queue"] if append_base_queue else []),
    )
    if code != 0:
        raise typer.Exit(code=code)

    if skip_frontier:
        typer.echo("Skipped frontier teacher (--skip-frontier)")
    else:
        args = [
            "--rubrics",
            "data/poc_synthetic/rubrics_frontier_collect.jsonl",
            "--min-reward",
            str(min_reward),
        ]
        if frontier_max > 0:
            args.extend(["--max-samples", str(frontier_max)])
        code = _run("rlvr_collect_frontier.py", *args)
        if code != 0:
            steps_failed += 1
            typer.echo("WARN: frontier collect failed — base POC augment still available")

    summary = {
        "poc_synthetic_dir": "data/poc_synthetic",
        "frontier_skipped": skip_frontier,
        "frontier_failed": steps_failed > 0,
        "next_steps": [
            "python scripts/flywheel.py train-cycle",
            "python scripts/evaluate.py --data data/novel_eval_cases.jsonl --max-samples 0",
        ],
    }
    out = _repo() / "data" / "poc_synthetic" / "pipeline_summary.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    typer.echo(f"Pipeline summary: {out}")


if __name__ == "__main__":
    app()
