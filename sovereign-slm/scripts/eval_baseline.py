#!/usr/bin/env python3
"""Run Phase-0 baseline evals: novel, real-world, adversarial, reliability."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


def _run_script(script: str, *args: str) -> int:
    repo = _repo()
    cmd = [sys.executable, str(repo / "scripts" / script), *args]
    typer.echo(f"$ {' '.join(cmd)}")
    return subprocess.call(cmd, cwd=repo)


@app.command()
def run(
    skip_model: bool = typer.Option(False, "--skip-model", help="Only export case sets and check isolation"),
) -> None:
    """Export eval sets, verify isolation, then run MLX evals when model is available."""
    repo = _repo()
    from sovereign_slm.adversarial_eval_cases import export_adversarial_eval_cases
    from sovereign_slm.eval_case_sets import verify_novel_eval_isolation
    from sovereign_slm.novel_eval_cases import export_novel_eval_cases
    from sovereign_slm.real_world_cases import export_real_world_cases

    export_novel_eval_cases(repo / "data" / "novel_eval_cases.jsonl")
    export_real_world_cases(repo / "data" / "real_world_cases.jsonl")
    export_adversarial_eval_cases(repo / "data" / "adversarial_eval_cases.jsonl")

    violations = verify_novel_eval_isolation(repo)
    if violations:
        for msg in violations:
            typer.echo(f"VIOLATION: {msg}")
        raise typer.Exit(code=1)
    typer.echo("OK — novel eval isolated from training")

    if skip_model:
        typer.echo("Skipping model eval (--skip-model)")
        return

    steps = [
        ("eval_novel.py", ["run", "--max-samples", "0"]),
        ("evaluate.py", ["--data", "data/real_world_cases.jsonl", "--max-samples", "0"]),
        ("eval_reliability.py", ["--rubrics", "data/novel_eval_cases.jsonl", "--max-samples", "0"]),
    ]
    failures = 0
    for script, args in steps:
        code = _run_script(script, *args)
        if code != 0:
            failures += 1
            typer.echo(f"WARN: {script} exited {code} (model may be unavailable)")

    summary = {
        "isolation_ok": True,
        "eval_scripts_failed": failures,
        "note": "See outputs/eval_runs/ for latest JSON summaries",
    }
    out = repo / "outputs" / "eval_runs" / "baseline_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    typer.echo(f"Wrote {out}")


if __name__ == "__main__":
    app()
