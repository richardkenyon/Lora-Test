#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)


@app.command()
def main(
    config: Path = typer.Option(Path("configs/qwen3_lora.yaml"), "--config"),
) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    config_path = config if config.is_absolute() else repo_root / config
    data_dir = repo_root / "data"
    train_path = data_dir / "train.jsonl"
    valid_path = data_dir / "valid.jsonl"

    if not train_path.exists() or not valid_path.exists():
        typer.echo("Missing data/train.jsonl or data/valid.jsonl. Run generate_synthetic.py first.")
        raise typer.Exit(code=1)

    cmd = [sys.executable, "-m", "mlx_lm", "lora", "--config", str(config_path)]
    typer.echo("Running: " + " ".join(cmd))
    subprocess.run(cmd, cwd=repo_root, check=True)


if __name__ == "__main__":
    app()
