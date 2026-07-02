#!/usr/bin/env python3
"""Evaluate journey / conversation scenarios (multi-turn → flattened triage)."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from sovereign_slm.inference import generate_triage, load_model
from sovereign_slm.journey import flatten_journey_input, load_journey_scenarios
from sovereign_slm.registry import active_adapter_path, ensure_bootstrap_active
from sovereign_slm.replay import outcome_from_prediction
from sovereign_slm.replay import ReplayCase
from sovereign_slm.schemas import Rubric, TriageOutput

app = typer.Typer(add_completion=False)
console = Console()


def _repo() -> Path:
    return Path(__file__).resolve().parents[1]


@app.command()
def main(
    scenarios: Path = typer.Argument(..., help="JSONL journey/conversation scenarios"),
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    max_samples: int = typer.Option(20, "--max-samples"),
    rag: bool = typer.Option(True, "--rag/--no-rag"),
) -> None:
    repo = _repo()
    ensure_bootstrap_active(repo)
    path = scenarios if scenarios.is_absolute() else repo / scenarios
    loaded = load_journey_scenarios(path)[:max_samples]

    model_obj, tokenizer = load_model(model, active_adapter_path(repo))
    outcomes = []

    for scenario in loaded:
        prompt = flatten_journey_input(scenario)
        result = generate_triage(
            model_obj,
            tokenizer,
            prompt,
            use_rag=rag,
            repo_root=repo,
        )
        predicted = result.adjusted or result.parsed
        case = ReplayCase(
            case_id=scenario.case_id,
            input=prompt,
            expected=scenario.expected,
            rubric=scenario.rubric,
            notes=scenario.notes,
        )
        outcomes.append(outcome_from_prediction(case, predicted=predicted, raw=result.raw))

    table = Table(title="Journey scenario eval")
    table.add_column("Case")
    table.add_column("Type")
    table.add_column("Score")
    table.add_column("Decision match")
    for scenario, outcome in zip(loaded, outcomes, strict=True):
        table.add_row(
            scenario.case_id,
            scenario.scenario_type.value,
            f"{outcome.rubric_score:.2f}",
            "yes" if outcome.decision_match else "no",
        )
    console.print(table)
    avg = sum(o.rubric_score for o in outcomes) / len(outcomes) if outcomes else 0.0
    typer.echo(json.dumps({"samples": len(outcomes), "avg_rubric_score": avg}, indent=2))


if __name__ == "__main__":
    app()
