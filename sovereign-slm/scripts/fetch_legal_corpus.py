#!/usr/bin/env python3
"""Download Privacy Act 2020 + OPC IPP pages into data/legal/corpus.jsonl."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from sovereign_slm.legal.corpus import save_corpus
from sovereign_slm.legal.fetch import fetch_all_chunks

app = typer.Typer(add_completion=False)
console = Console()


@app.command()
def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    typer.echo("Fetching NZ Privacy Act primary sources…")
    typer.echo("  • legislation.govt.nz — Privacy Act 2020 (ss 11, 22 / IPPs)")
    typer.echo("  • privacy.org.nz — IPP guidance pages 1–13 + 3A")
    typer.echo("  • privacy.org.nz — IPP 12 overseas + HIPC overview")

    try:
        chunks = fetch_all_chunks()
    except RuntimeError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc

    if not chunks:
        typer.echo("No chunks fetched.", err=True)
        raise typer.Exit(code=1)

    path = save_corpus(chunks, repo_root)
    table = Table(title="Legal corpus")
    table.add_column("Type")
    table.add_column("Count")
    by_type: dict[str, int] = {}
    for chunk in chunks:
        by_type[chunk.source_type] = by_type.get(chunk.source_type, 0) + 1
    for kind, count in sorted(by_type.items()):
        table.add_row(kind, str(count))
    console.print(table)
    typer.echo(f"Wrote {len(chunks)} chunks → {path.relative_to(repo_root)}")


if __name__ == "__main__":
    app()
