#!/usr/bin/env bash
# Copy sovereign-slm source into this repo for a self-contained checkout (optional).
set -euo pipefail
SRC="$(cd "$(dirname "$0")/../.." && pwd)/sovereign-slm"
DEST="$(cd "$(dirname "$0")/.." && pwd)/experiments/sovereign-slm-code"
if [[ ! -d "$SRC" ]]; then
  echo "sovereign-slm not found at $SRC" >&2
  exit 1
fi
rsync -a --delete \
  --exclude .venv --exclude __pycache__ --exclude '*.safetensors' \
  --exclude data/*.jsonl --exclude outputs/runs --exclude outputs/adapters \
  "$SRC/" "$DEST/"
echo "Synced to $DEST"
