#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

import typer

from sovereign_slm.decision_support import posture_banner
from sovereign_slm.inference import generate_triage, load_model
from sovereign_slm.registry import active_adapter_path, ensure_bootstrap_active, load_registry
from sovereign_slm.review import capture_feedback_cli
from sovereign_slm.triage_brief import format_triage_brief_text

app = typer.Typer(add_completion=False)


@app.command()
def main(
    model: str = typer.Option("mlx-community/Qwen3-1.7B-4bit", "--model"),
    adapter: Path | None = typer.Option(None, "--adapter"),
    max_tokens: int = typer.Option(512, "--max-tokens"),
    log_feedback: bool = typer.Option(True, "--log-feedback/--no-log-feedback"),
    rag: bool = typer.Option(True, "--rag/--no-rag", help="Retrieve Privacy Act / OPC sources"),
    rag_top_k: int = typer.Option(5, "--rag-top-k"),
) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    ensure_bootstrap_active(repo_root)
    registry = load_registry(repo_root)

    if adapter is None:
        adapter_path = active_adapter_path(repo_root)
    else:
        adapter_path = adapter if adapter.is_absolute() else repo_root / adapter

    model_obj, tokenizer = load_model(model, adapter_path)
    active_id = registry.active_run_id

    typer.echo("NZ Privacy Act triage chat (flywheel logging enabled)")
    typer.echo(posture_banner())
    typer.echo(f"Active run: {active_id or 'default'}")
    if rag:
        typer.echo(f"Legal RAG: on (top {rag_top_k} chunks from data/legal/corpus.jsonl)")
    typer.echo("Type 'exit' to quit.\n")

    while True:
        user_input = typer.prompt("Scenario")
        if user_input.strip().lower() in {"exit", "quit"}:
            break

        result = generate_triage(
            model_obj,
            tokenizer,
            user_input,
            max_tokens=max_tokens,
            use_rag=rag,
            repo_root=repo_root,
            rag_top_k=rag_top_k,
        )
        if result.citations:
            typer.echo(f"[legal sources: {', '.join(result.citations[:3])}{'…' if len(result.citations) > 3 else ''}]")
        parsed = result.adjusted or result.parsed
        if parsed is not None:
            if result.adjusted and result.parsed and result.adjusted.decision != result.parsed.decision:
                typer.echo(
                    f"[low confidence — adjusted {result.parsed.decision.value} "
                    f"→ {result.adjusted.decision.value}]"
                )
            typer.echo(format_triage_brief_text(parsed))
        else:
            typer.echo(result.raw)
        typer.echo("")

        if log_feedback:
            from sovereign_slm.flywheel import load_flywheel_config

            cfg = load_flywheel_config(repo_root)
            dual = bool((cfg.get("reviewer") or {}).get("dual_review", False))
            capture_feedback_cli(
                repo_root, user_input, result.raw, parsed, active_id, dual_review=dual
            )


if __name__ == "__main__":
    app()
