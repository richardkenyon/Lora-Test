# sovereign-slm

Train a small, local language model for **Privacy Act 2020 triage** — NZ agencies deciding whether a proposed use or disclosure of personal information can proceed, needs more context, must escalate, or should be redesigned.

This repo is **decision support**, not legal advice. It is grounded in:

- [Privacy Act 2020 Information Privacy Principles (IPPs)](https://www.privacy.org.nz/privacy-principles/)
- [IPP 12 — disclosure outside New Zealand](https://www.privacy.org.nz/privacy-principles/12/)
- [Health Information Privacy Code 1994](https://www.privacy.org.nz/privacy-act-2020/privacy-codes-of-practice/health-information-privacy-code/) where health scenarios apply

## Quick start

```bash
cd sovereign-slm
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# 0. Fetch Privacy Act + OPC primary sources (legal RAG corpus)
python scripts/fetch_legal_corpus.py

# 1. Generate NZ-centric synthetic training data
python scripts/generate_synthetic.py --train 1000 --valid 150 --test 150

# 2. Fine-tune Qwen3 with LoRA (Apple Silicon)
python scripts/train_lora_mlx.py --config configs/qwen3_lora.yaml

# 3. Evaluate against held-out IPP rubrics (RAG on by default — matches serve.py)
python scripts/evaluate.py --adapter outputs/adapters --max-samples 50
python scripts/evaluate.py --adapter outputs/adapters --no-rag --max-samples 10  # adapter-only ablation

# 4. Chat with the adapter locally (RAG on by default)
python scripts/serve.py

# Presenter demo — split view: engine (how) + road (live triage)
pip install -e ".[demo]"
streamlit run scripts/demo_app.py
# Talk track: docs/demo-talk-track.md — "Left is the garage; right is the test drive."
python scripts/serve.py --no-rag   # adapter only, no statute retrieval

# 5. Continuous learning flywheel (Tacit-style loop)
python scripts/flywheel.py status
python scripts/flywheel.py ingest          # feedback events → training queue
python scripts/flywheel.py train-cycle     # merge → train candidate → eval
python scripts/flywheel.py promote --run-id run-YYYYMMDD-HHMMSS
python scripts/flywheel.py reliability     # multi-sample variance check
```

## What the model returns

Structured JSON aligned to NZ privacy law concepts:

| Field | Meaning |
|-------|---------|
| `relevant_ipps` | e.g. `["IPP 1", "IPP 10", "IPP 12"]` |
| `applicable_code` | `Privacy Act 2020` or `Health Information Privacy Code 1994` |
| `lawful_basis` | original purpose, directly related, authorisation, etc. |
| `overseas_disclosure` | whether IPP 12 analysis is triggered |
| `ipp12_gateway` | agent exception, model clauses, comparable law, unknown, etc. |
| `decision` | `ask_clarifying_question \| proceed_with_controls \| escalate_to_privacy_owner \| reject_or_redesign` |

## NZ-centric synthetic data

Scenarios are drawn from a **curated catalog** (`scenario_catalog.py`) with stratified sampling so every split covers:

- **All IPPs 1–13** (including **IPP 3A**)
- **IPP 10/11 legislative pathways** (original purpose, directly related, authorisation, de-identified, maintenance of law, serious threat)
- **IPP 12 overseas gateways** (s 11 agent, model clauses, comparable law, recipient in NZ, informed authorisation, prescribed scheme)
- **Health Information Privacy Code 1994** overlay scenarios

After generation, inspect `data/coverage_report.json` for IPP and pathway counts.

## Legal grounding (Privacy Act primary sources)

The model is **not** trained on statute text by default. At inference, optional **RAG** retrieves chunks from `data/legal/corpus.jsonl`:

- **Privacy Act 2020** ss 11 & 22 from legislation.govt.nz
- **OPC IPP guidance** pages 1–13 (+ 3A) with embedded Act references
- **IPP 12 overseas** and **HIPC** overview from privacy.org.nz

```bash
python scripts/fetch_legal_corpus.py   # refresh corpus
python scripts/serve.py --rag          # retrieve top-k chunks per scenario
```

See `data/legal/README.md` for sources and limits. Still **decision support**, not legal advice.

## Human + machine decision design

Adapted from SunPork / Horizon producer-journey research (`sunpork-feed-predictor`):

- [`docs/human-decision-privacy-officer-journey.md`](docs/human-decision-privacy-officer-journey.md) — five-step journey, product rules
- [`docs/research-transfer-sunpork.md`](docs/research-transfer-sunpork.md) — what transferred and what did not
- `decision_support.py` — assist-not-replace posture, confidence fallback, override reason codes

## Continuous learning flywheel

Inspired by [Tacit Intelligence](https://www.tacitintelligence.co/) — deploy, capture expert feedback, retrain, verify, promote:

```text
Deploy (serve.py) → Capture (accept/reject/correct) → Ingest → Train cycle → Promote
```

| Stage | Command | What happens |
|-------|---------|--------------|
| **Deploy** | `python scripts/serve.py` | Uses active adapter from `outputs/registry.json`; prompts for feedback after each response |
| **Capture** | interactive in serve | Events append to `data/feedback/events.jsonl` |
| **Ingest** | `python scripts/flywheel.py ingest` | Accept/correct/OOD events → `data/feedback/training_queue.jsonl` |
| **Learn** | `python scripts/flywheel.py train-cycle` | Merges base train + queue; **resumes LoRA from active adapter**; saves candidate to `outputs/runs/{run_id}/` |
| **Verify** | automatic in train-cycle | Rubric eval on test set + optional reliability (multi-sample) report |
| **Promote** | `python scripts/flywheel.py promote --run-id …` | Copies winning adapter if **synthetic + novel + worst-of-k** gates pass (`configs/flywheel.yaml`) |

Promotion gates (default): test rubric avg ≥ 0.90, novel ≥ 0.75, novel decision match ≥ 0.65, worst-of-k ≥ 0.70, must not regress vs active model. Inspect blocked runs: `flywheel promotion-gates --run-id …`.

**Eval parity:** `evaluate.py`, flywheel promotion, and `serve.py` all use legal RAG by default (`configs/flywheel.yaml` → `eval.use_rag: true`). Use `--no-rag` on evaluate for adapter-only ablation.

## Verify (POC)

```bash
pip install -e ".[dev]"
python -m pytest tests/ -q
python scripts/flywheel.py status
python scripts/flywheel.py curriculum
python scripts/replay_cases.py data/feedback/holdout.jsonl --max-samples 2
python scripts/evaluate.py --data data/real_world_cases.jsonl --max-samples 12
python scripts/eval_novel.py export && python scripts/eval_novel.py check-isolation
python scripts/eval_novel.py run --max-samples 0   # all novel cases (requires MLX + adapter)
python scripts/eval_baseline.py                    # export all eval sets + run baselines
python scripts/eval_reliability.py --rubrics data/novel_eval_cases.jsonl --max-samples 0
python scripts/ablate_rlvr.py baseline --label active --rubrics data/novel_eval_cases.jsonl
python scripts/eval_frontier.py status
python scripts/eval_frontier.py run --data data/novel_eval_cases.jsonl --max-samples 3
python scripts/eval_journey.py data/journey_scenarios.jsonl
```

**Implemented (non-platform):**

| Capability | Command / location |
|------------|-------------------|
| Officer review (CLI + demo) | accept / reject / correct / **OOD** |
| Multi-reviewer dual confirm | `reviewer.dual_review` in flywheel.yaml; `flywheel reviews` |
| OOD adaptive curriculum | `flywheel curriculum`; wired into `train-cycle` |
| Replay pilot tooling | `replay_cases.py`, `import_replay_cases.py`, `export_replay_feedback.py` |
| Real-world OPC cases | `data/real_world_cases.jsonl`, `scripts/real_world_cases.py` (12 positive/negative) |
| **Novel held-out eval** | `data/novel_eval_cases.jsonl`, `scripts/eval_novel.py` (**not trained on**) |
| **Adversarial reasoning eval** | `data/adversarial_eval_cases.jsonl`, reasoning veto in `scoring.py` |
| **pass@k / worst-of-k** | `scripts/eval_reliability.py`, `scripts/ablate_rlvr.py` |
| **Frontier API baseline** | `scripts/eval_frontier.py` (reuses `cyber-agent/.env`) |
| **POC synthetic suite** | `scripts/generate_poc_suite.py`, `docs/poc-data-suite.md` |
| **Frontier teacher RLVR** | `scripts/rlvr_collect_frontier.py`, `scripts/poc_data_pipeline.py` |
| **Officer gold template** | `data/officer_gold_template.jsonl`, `data/officer_gold_README.md` |
| Journey / conversation eval | `eval_journey.py`, `data/journey_scenarios.jsonl` |
| RLVR-lite + CUDA GRPO | `rlvr_collect.py`; `train_grpo.py` with `.[cuda]` |
| 8B scale | `configs/qwen3_8b_lora.yaml` |

**Platform gaps (deliberate):** Tacit MCP, Scenario Designer UI, hosted VPC.

## Project layout

```text
sovereign-slm/
  configs/              # MLX LoRA + flywheel promotion gates
  data/                 # generated JSONL + feedback/flywheel queues
  scripts/              # CLI entrypoints (generate, train, eval, serve, flywheel)
  src/sovereign_slm/    # NZ law, generator, inference, parsing/, scoring, feedback, flywheel
  outputs/              # adapters, registry.json, versioned runs/
```

## Hardware notes

| Machine | Base model | Training |
|---------|------------|----------|
| Mac M-series, 16 GB | `Qwen3-0.6B` or `Qwen3-1.7B` | MLX LoRA |
| Mac M-series, 32+ GB | `Qwen3-4B` | MLX LoRA |
| NVIDIA 24+ GB | `Qwen3-4B` / `Qwen3-8B` | optional CUDA stack |

## Disclaimer

This project helps teams **ask the right NZ privacy questions faster**. It does not determine legal compliance. Escalate to your privacy officer or qualified counsel for binding decisions.

## References

- [Office of the Privacy Commissioner — Privacy principles](https://www.privacy.org.nz/privacy-principles/)
- [Sending information overseas (IPP 12 guidance)](https://www.privacy.org.nz/responsibilities/disclosing-personal-information-outside-new-zealand/)
- [Phi-3 Technical Report](https://arxiv.org/abs/2404.14219) — data quality over raw scale
- [LoRA](https://arxiv.org/abs/2106.09685) / [QLoRA](https://arxiv.org/abs/2305.14314) — efficient fine-tuning
