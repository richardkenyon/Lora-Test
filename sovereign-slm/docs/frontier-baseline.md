# Frontier baseline — shared with cyber-agent

Privacy SLM frontier eval reuses **the same environment variables** as `cyber-agent` (`LLM_PROVIDER`, Azure OpenAI, Anthropic, etc.).

## Quick start

1. Ensure `../cyber-agent/.env` exists with your demo credentials (or copy vars into `sovereign-slm/.env`).
2. Check config (no secrets printed):

```bash
cd sovereign-slm
python scripts/eval_frontier.py status
```

3. Run on novel held-out set (same rubrics as MLX):

```bash
python scripts/eval_frontier.py run --data data/novel_eval_cases.jsonl --max-samples 0
python scripts/eval_frontier.py run --data data/real_world_cases.jsonl --max-samples 0
```

Results: `outputs/eval_runs/latest_frontier.json`

## Compare local vs frontier

```bash
python scripts/evaluate.py --data data/novel_eval_cases.jsonl --max-samples 0
python scripts/eval_frontier.py run --data data/novel_eval_cases.jsonl --max-samples 0
python scripts/ablate_rlvr.py compare-runs   # flywheel runs only
```

| Backend | Script | Typical use |
|---------|--------|-------------|
| MLX + LoRA | `evaluate.py` | Sovereign 1.7B specialist |
| Frontier API | `eval_frontier.py` | GPT-4o / Claude / Azure deployment from cyber demo |

## Env vars (from cyber-agent)

| Variable | Example |
|----------|---------|
| `LLM_PROVIDER` | `azure_openai`, `anthropic`, `openai`, `ollama` |
| `LLM_MODEL` | `gpt-4o` or deployment name |
| `LLM_TEMPERATURE` | `0.1` |
| `LLM_MAX_TOKENS` | `1024` |
| `AZURE_OPENAI_ENDPOINT` | `https://….openai.azure.com` |
| `AZURE_OPENAI_KEY` | (secret) |
| `AZURE_OPENAI_DEPLOYMENT` | `gpt-4o` |
| `ANTHROPIC_API_KEY` | (secret) |
| `OPENAI_API_KEY` | (secret) |

Load order: `sovereign-slm/.env` then `../cyber-agent/.env` (first file wins per key).

## Notes

- Same **system prompt**, **RAG**, **rubric scoring**, and **reasoning veto** as local MLX eval.
- Cyber uses async `LLMClient`; sovereign uses a thin sync mirror (`frontier_client.py`) — same HTTP contracts.
- Do not commit `.env` files.
