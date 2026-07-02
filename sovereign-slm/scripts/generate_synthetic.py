#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

import typer

from sovereign_slm.generator import generate_dataset
from sovereign_slm.nz_law import ALL_IPPS, LegislativePathway

app = typer.Typer(add_completion=False)


@app.command()
def main(
    train: int = typer.Option(1000, "--train"),
    valid: int = typer.Option(150, "--valid"),
    test: int = typer.Option(150, "--test"),
    seed: int = typer.Option(42, "--seed"),
    data_dir: Path = typer.Option(Path("data"), "--data-dir"),
) -> None:
    report = generate_dataset(train, valid, test, seed, data_dir)
    typer.echo(f"Generated {train}/{valid}/{test} examples in {data_dir}")
    typer.echo(f"Coverage report: {data_dir / 'coverage_report.json'}")
    train_report = report["train"]
    typer.echo(f"Train primary IPPs covered: {len(train_report['primary_ipp_counts'])} / {len(ALL_IPPS)}")
    typer.echo(
        f"Train pathways covered: {len(train_report['pathway_counts'])} / {len(LegislativePathway)}"
    )
    if train_report["missing_primary_ipps"]:
        typer.echo(f"Missing IPPs: {train_report['missing_primary_ipps']}")
    if train_report["missing_pathways"]:
        typer.echo(f"Missing pathways: {train_report['missing_pathways']}")


if __name__ == "__main__":
    app()
