# POC synthetic data suite

Comprehensive training augmentation for the privacy triage POC.

## What it includes

| Source | Scenarios | Role |
|--------|-----------|------|
| `scenario_catalog.py` | 34 | Base IPP/pathway coverage |
| `synthetic_poc_suite.py` | 34+ | POC expansion (local gov, health, HR, overseas, analytics) |
| Mutations | 200+ default | City/agency narrative variants |
| Frontier teacher | optional | High-reward GPT labels → `rlvr_queue.jsonl` |

## One-command pipeline

```bash
cd sovereign-slm
python scripts/poc_data_pipeline.py run
```

Steps:

1. `generate_poc_suite.py` → `data/poc_synthetic/`
2. `rlvr_collect_frontier.py` → `data/feedback/rlvr_queue.jsonl` (uses cyber-agent `.env`)
3. Summary → `data/poc_synthetic/pipeline_summary.json`

Skip frontier API (synthetic only):

```bash
python scripts/poc_data_pipeline.py run --skip-frontier
```

## Outputs

| File | Purpose |
|------|---------|
| `train_augment.jsonl` | MLX SFT rows (~300+ default) |
| `rubrics_augment.jsonl` | Gold rubrics for eval |
| `rubrics_frontier_collect.jsonl` | Prompts for frontier teacher |
| `manifest.json` | Coverage + counts |

## Train local adapter

```bash
# Option A: append POC augment to flywheel queue (done by --append-queue)
python scripts/generate_poc_suite.py --append-queue

# Option B: frontier teacher distillation
python scripts/rlvr_collect_frontier.py --max-samples 20   # cost control
python scripts/flywheel.py train-cycle
```

## Isolation

POC narratives are **disjoint from `novel_eval_cases.jsonl`** (held-out eval). `generate_poc_suite.py` fails if overlap detected.

## Frontier teacher settings

Same env as cyber demo — see [frontier-baseline.md](./frontier-baseline.md).

- `--min-reward 0.85` — only frontier outputs passing rubric vs gold
- `--gold-on-parse-fail` — use rubric gold when frontier JSON fails to parse
