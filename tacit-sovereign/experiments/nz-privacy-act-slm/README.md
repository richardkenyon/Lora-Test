# NZ Privacy Act SLM — Tacit-style local experiment

**Implementation:** [`../../../sovereign-slm`](../../../sovereign-slm) (sibling repo under `Repos/`)

This folder documents how our open experiment reproduces Tacit Intelligence's **publicly described** workflow for a narrow NZ privacy-law triage task — without their MCP server, Scenario Designer UI, or hosted multi-tenant platform.

**Last synced:** 2026-07-02 (non-platform gaps filled: curriculum, multi-review, journey eval, CUDA GRPO, 8B configs, replay import/export).

## Use case

**Input:** plain-language scenario (proposed use/disclosure of personal information), or multi-turn journey/conversation thread

**Output:** structured JSON — relevant IPPs, legislative pathway, IPP 12 gateway, decision (`ask_clarifying_question | proceed_with_controls | escalate_to_privacy_owner | reject_or_redesign`)

**Domain:** Privacy Act 2020, IPPs 1–13 (+ 3A), Health Information Privacy Code where applicable

## Parity at a glance (non-platform scope)

| Lens | Closeness | Notes |
|------|-----------|-------|
| Methodology / story | **High (~85%)** | Scenarios + rubrics + SFT + flywheel + RLVR path |
| Runnable local POC | **High (~80%)** | End-to-end on Mac MLX; CUDA GRPO optional |
| Training depth | **Medium-high (~65%)** | SFT + RLVR-lite + CUDA GRPO script; not Tacit hosted RL |
| Product / platform | **Low (~20%)** | No MCP, Scenario Designer UI, cohorts, VPC — **out of scope** |
| Production readiness | **Low–medium** | Pilot tooling exists; needs real agency volume |

## Mapping to Tacit's four pillars

### 01 — Evaluations (scenario + rubric)

| Tacit concept | Our implementation | Status |
|---------------|-------------------|--------|
| Decision tasks | `scenario_catalog.py`, `data/rubrics.jsonl` | ✅ |
| Journey / conversation scenarios | `journey.py`, `data/journey_scenarios.jsonl`, `eval_journey.py` | ✅ |
| Rubric scoring | `scoring.score_prediction()` | ✅ |
| Variance / reliability | `flywheel.evaluate_reliability()` | ✅ |
| Officer replay / counterfactual regret | `replay.py`, `replay_cases.py`, `holdout.jsonl` | ✅ |
| Replay import / gap export | `import_replay_cases.py`, `export_replay_feedback.py` | ✅ |
| Scenario Designer UI | Python + JSONL + Streamlit | ⚠️ pattern only (platform) |
| Cohorts / personas | Not built | ⬜ platform |

**Current eval:** ~0.996 rubric avg on 50-test SFT slice (harness, not legal sign-off).

### 02 — Hosted training (SFT → RLVR)

| Stage | Tacit (public) | Our experiment | Status |
|-------|----------------|----------------|--------|
| Synthetic scenarios | Proprietary + expert review | `generator.py` | ✅ |
| SFT (1.7B laptop) | Managed workflows | MLX LoRA `qwen3_lora.yaml` | ✅ |
| SFT (8B scale) | Qwen3-8B public story | `qwen3_8b_lora.yaml`, `qwen3_8b_lora_flywheel.yaml` | ✅ configs |
| Rubrics as reward | GRPO / verifiable reward | `reward.py` | ✅ |
| RLVR-lite (MLX) | ReST / rejection sampling | `rlvr.py`, `rlvr_collect.py` | ✅ |
| CUDA GRPO | Full policy-gradient RL | `grpo_train.py`, `train_grpo.py` | ✅ (needs GPU + `.[cuda]`) |
| Flywheel merge RLVR + OOD | Adaptive curriculum | `curriculum.py` in `train-cycle` | ✅ |

### 03 — Deployment

| Tacit (public) | Our experiment | Status |
|----------------|----------------|--------|
| LoRA hot-swap, traceability | `registry.py`, `flywheel promote` | ✅ |
| Local inference + RAG | `serve.py`, `inference.py` | ✅ |
| Presenter demo + trace | `demo_app.py`, dynamic trace height | ✅ |
| Officer review (CLI + demo) | `review.py`, `demo_review.py` — accept/reject/correct/OOD | ✅ |
| VPC / multi-tenant | Not built | ⬜ platform |

### 04 — Continuous learning (flywheel)

```text
serve / demo → events.jsonl → [dual review?] → ingest (OOD ×N)
            → curriculum (OOD rubrics + RLVR boost) → train-cycle → promote
```

| Component | Location | Status |
|-----------|----------|--------|
| Feedback capture | `feedback.py`, `review.py` | ✅ |
| OOD label + curriculum | `FeedbackLabel.OOD`, `curriculum.py`, `flywheel curriculum` | ✅ |
| Multi-reviewer (dual confirm) | `multi_review.py`, `flywheel reviews` | ✅ |
| RLVR queue | `rlvr_queue.jsonl` | ✅ |
| Officer holdout eval | `holdout.jsonl` | ✅ |
| Promotion gates | `configs/flywheel.yaml` | ✅ |
| MCP ingest → scenarios | Not built | ⬜ platform |

## Remaining gaps (platform only)

| Item | Why skipped |
|------|-------------|
| Tacit MCP | Product — Confluence/Slack/SharePoint ingest |
| Scenario Designer UI | Product — visual scenario authoring |
| Cohorts / team compare | Product — session/cohort model |
| Hosted VPC inference | Product — multi-tenant deploy |

## Evidence commands

From `sovereign-slm`:

```bash
pip install -e ".[dev]"
python -m pytest tests/ -q

python scripts/flywheel.py status
python scripts/flywheel.py curriculum
python scripts/flywheel.py reviews list

python scripts/replay_cases.py data/feedback/holdout.jsonl
python scripts/import_replay_cases.py data/templates/pilot_cases.jsonl
python scripts/export_replay_feedback.py outputs/replay/report.json --dry-run

python scripts/eval_journey.py data/journey_scenarios.jsonl
python scripts/rlvr_collect.py --draws 4 --min-reward 0.85

# CUDA GRPO (NVIDIA + pip install -e ".[cuda]")
python scripts/train_grpo.py --max-samples 50 --max-steps 30

streamlit run scripts/demo_app.py
```

## Human + machine decision design

- [`../../../sovereign-slm/docs/human-decision-privacy-officer-journey.md`](../../../sovereign-slm/docs/human-decision-privacy-officer-journey.md)
- [`../../../sovereign-slm/docs/research-transfer-sunpork.md`](../../../sovereign-slm/docs/research-transfer-sunpork.md)

## Investment validation (Tacit due diligence)

- [`../../docs/investment-validation-pack.md`](../../docs/investment-validation-pack.md)
- [`../../docs/validation-checklist.md`](../../docs/validation-checklist.md)
- Novel eval (never trained): `sovereign-slm/data/novel_eval_cases.jsonl` + `scripts/eval_novel.py`
