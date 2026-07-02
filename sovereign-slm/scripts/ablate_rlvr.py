#!/usr/bin/env python3
"""SFT vs RLVR ablation — compare eval metrics across runs or rubric sets."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def baseline(
    rubrics: Path = typer.Option(Path("data/novel_eval_cases.jsonl"), "--rubrics", "-r"),
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    adapter: Path | None = typer.Option(None, "--adapter"),
    max_samples: int = typer.Option(0, "--max-samples", help="0 = all rows"),
    k: int = typer.Option(4, "--k"),
    label: str = typer.Option("active", "--label", help="Row label in ablation CSV"),
) -> None:
    """Record pass@1, pass@k, worst-of-k, and rubric avg for one adapter."""
    from sovereign_slm.eval_reliability import run_reliability_eval
    from sovereign_slm.eval_runner import run_rubric_eval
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

    base_model = model or cfg.get("base_model", "mlx-community/Qwen3-1.7B-4bit")
    ev = cfg.get("eval") or {}
    use_rag = bool(ev.get("use_rag", True))
    rag_top_k = int(ev.get("rag_top_k", 5))

    rubric_eval = run_rubric_eval(
        repo,
        adapter_path,
        rubrics_path,
        model=base_model,
        max_samples=max_samples,
        use_rag=use_rag,
        rag_top_k=rag_top_k,
    )
    reliability = run_reliability_eval(
        repo,
        adapter_path,
        rubrics_path,
        model=base_model,
        max_samples=max_samples,
        k=k,
        use_rag=use_rag,
        rag_top_k=rag_top_k,
    )

    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "label": label,
        "rubrics": str(rubrics_path.relative_to(repo) if rubrics_path.is_relative_to(repo) else rubrics_path),
        "adapter": str(adapter_path.relative_to(repo) if adapter_path and adapter_path.is_relative_to(repo) else adapter_path),
        "rubric_avg": rubric_eval["average_score"],
        "decision_match_rate": rubric_eval["decision_match_rate"],
        "pass_at_1_avg": reliability["pass_at_1_avg"],
        "pass_at_k_rate": reliability["pass_at_k_rate"],
        "worst_of_k_avg": reliability["worst_of_k_avg"],
        "samples": rubric_eval["samples"],
    }

    out_dir = repo / "outputs" / "ablation"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{label}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')}.json"
    json_path.write_text(json.dumps(row, indent=2), encoding="utf-8")

    csv_path = out_dir / "ablation_results.csv"
    write_header = not csv_path.exists()
    with csv_path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(row)

    typer.echo(json.dumps(row, indent=2))
    typer.echo(f"Appended {csv_path}")


@app.command()
def compare_runs(
    run_a: str = typer.Argument(..., help="First run_id from registry"),
    run_b: str = typer.Argument(..., help="Second run_id from registry"),
) -> None:
    """Compare eval_report.json metrics between two flywheel runs."""
    repo = _repo()
    rows = []
    for run_id in (run_a, run_b):
        report_path = repo / "outputs" / "runs" / run_id / "eval_report.json"
        if not report_path.exists():
            typer.echo(f"Missing report for {run_id}: {report_path}")
            raise typer.Exit(code=1)
        report = json.loads(report_path.read_text(encoding="utf-8"))
        rows.append(
            {
                "run_id": run_id,
                "test_avg": report.get("test", {}).get("average_score"),
                "novel_avg": report.get("novel", {}).get("average_score"),
                "novel_decision": report.get("novel", {}).get("decision_match_rate"),
                "worst_of_k": report.get("reliability", {}).get("worst_of_k_avg"),
                "pass_at_1": report.get("reliability", {}).get("pass_at_1_avg"),
            }
        )
    typer.echo(json.dumps(rows, indent=2))


if __name__ == "__main__":
    app()
