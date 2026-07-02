from __future__ import annotations

from pathlib import Path

import typer

from sovereign_slm.generator import generate_dataset

app = typer.Typer(add_completion=False, no_args_is_help=True)


@app.command()
def generate(
    train: int = typer.Option(1000, help="Training examples"),
    valid: int = typer.Option(150, help="Validation examples"),
    test: int = typer.Option(150, help="Test examples"),
    seed: int = typer.Option(42, help="Random seed"),
    data_dir: Path = typer.Option(Path("data"), help="Output directory"),
) -> None:
    generate_dataset(train, valid, test, seed, data_dir)
    typer.echo(f"Wrote dataset to {data_dir}")


if __name__ == "__main__":
    app()
