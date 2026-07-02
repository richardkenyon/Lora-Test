# Lora-Test

NZ Privacy Act triage SLM (MLX LoRA) + Tacit methodology reference archive.

| Path | Contents |
|------|----------|
| [`sovereign-slm/`](sovereign-slm/) | Local Qwen3-1.7B LoRA stack — train, eval, flywheel, Streamlit demo, frontier baseline |
| [`tacit-sovereign/`](tacit-sovereign/) | Public Tacit archive, investment validation pack, emulation roadmap |

## Quick start (sovereign-slm)

```bash
cd sovereign-slm
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,demo]"
python -m pytest tests/ -q
python scripts/eval_frontier.py status   # reuses ../cyber-agent/.env if present
```

See [`sovereign-slm/README.md`](sovereign-slm/README.md) and [`tacit-sovereign/docs/investment-validation-pack.md`](tacit-sovereign/docs/investment-validation-pack.md).

## Note

LoRA adapter weights (`*.safetensors`) are not committed — train locally or download separately.
