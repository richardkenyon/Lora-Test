# Tacit Intelligence — investment validation pack

**Purpose:** Everything in-repo to **validate Tacit’s public approach** before commercial investment — without relying on their platform, MCP, or unpublished benchmarks.

**You are not validating “Tacit the company” here.** You are validating whether the **published method** (scenarios → rubrics → SFT → RLVR → flywheel → measured deploy) works for **your** high-stakes judgment domain.

---

## 1. What Tacit publicly claims

| Claim | Source | Verifiable without Tacit? |
|-------|--------|---------------------------|
| Expert judgment can be captured as **scenarios + rubrics** | [docs.tacitintelligence.co](https://docs.tacitintelligence.co/) | **Yes** — author scenarios in JSONL |
| **RLVR** beats imitation-only for specialist tasks | [methodology](https://www.tacitintelligence.co/methodology), Nourish case study | **Partially** — run SFT vs RLVR-lite locally |
| Small models beat frontier on **domain** benchmarks | Home, Nourish (390×, +145%), Insurance (+28%, 106 scenarios) | **No** — need their benchmark or your own gold set |
| **Four pillars:** Eval → Train → Deploy → Continuous learning | Home | **Yes** — mapped in `sovereign-slm` |
| MCP ingests Confluence/Slack/… → scenarios | Home | **No** — product-only |
| VPC deploy, ≤3s cold start, multi-LoRA | Home / marketing | **No** — need technical diligence call |
| “World’s largest database on expert judgment” | About | **No** — qualitative / trust |

**Archived snapshots:** `tacit-sovereign/archive/tacit/` (manifest: `archive/tacit/manifest.yaml`).

---

## 2. Three-layer validation model

```text
Layer A — Method soundness     → read methodology + bibliography (this repo)
Layer B — Method reproducibility → run sovereign-slm end-to-end on YOUR domain slice
Layer C — Tacit-specific uplift  → pilot with Tacit (only after A+B pass your bar)
```

**Do not skip to Layer C.** Nourish numbers are not transferable to NZ Privacy Act triage without your own gold labels.

---

## 3. Layer A — Method soundness (desk research)

### 3.1 Read order (~2–3 hours)

1. [archive/tacit/website/methodology.md](../archive/tacit/website/methodology.md) — RLVR spectrum, pass@k vs worst-of-k  
2. [docs/tacit-research-bibliography.md](./tacit-research-bibliography.md) — all 21 cited papers  
3. [archive/tacit/docs/scenario-types-decision-tasks.md](../archive/tacit/docs/scenario-types-decision-tasks.md) — **“correct decision + wrong reasoning = fail”**  
4. [archive/tacit/website/case-studies-nourish.md](../archive/tacit/website/case-studies-nourish.md) — RL > imitation claim  
5. [experiments/nz-privacy-act-slm/README.md](../experiments/nz-privacy-act-slm/README.md) — our parity / gaps  

### 3.2 Method hypotheses to accept or reject

| Hypothesis | Falsification test |
|------------|-------------------|
| Rubrics provide **dense verifiable reward** in non-math domains | Rubric score correlates with expert labels on ≥30 held-out cases |
| **RLVR** improves **worst-of-k** reliability, not just pass@1 | Multi-sample eval: variance drops after RLVR stage |
| **Flywheel** (corrections → retrain → promote) beats one-shot SFT | Holdout score after one flywheel cycle vs baseline |
| **Small + specialist** beats **large + general** on domain JSON | Same rubric: Qwen3-1.7B+LoRA vs base Qwen3-1.7B vs frontier API (optional) |

---

## 4. Layer B — Independent reproduction (`sovereign-slm`)

Our open experiment implements Tacit’s **non-platform** stack for NZ Privacy Act triage.

### 4.1 One-time setup

```bash
cd ../sovereign-slm
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,demo]"
python scripts/generate_synthetic.py --train 1000 --valid 150 --test 150
python scripts/train_lora_mlx.py --config configs/qwen3_lora.yaml
```

### 4.2 Validation runs (evidence bundle)

Run all of these; save outputs under `outputs/eval_runs/` for your investment memo.

| Step | Command | What it validates |
|------|---------|-------------------|
| **Synthetic holdout** | `python scripts/evaluate.py --adapter outputs/adapters --max-samples 50` | Tacit pillar 01 — rubric eval gate |
| **Novel OPC cases** (never trained) | `python scripts/eval_novel.py run --max-samples 0` | Generalization — **critical for investment** |
| **Real-world OPC set** | `python scripts/evaluate.py --data data/real_world_cases.jsonl --max-samples 12` | Public gold scenarios |
| **Reliability / variance** | `python scripts/flywheel.py train-cycle` then read `eval_report.json` → `reliability` | Tacit pass@k / worst-of-k story |
| **Officer replay** | `python scripts/replay_cases.py data/novel_eval_cases.jsonl --report outputs/replay/novel.json` | Counterfactual regret |
| **RLVR-lite** | `python scripts/rlvr_collect.py --draws 4 --min-reward 0.85` | Rubric-as-reward collection |
| **Flywheel loop** | `python scripts/flywheel.py train-cycle` + `promote` | Pillar 04 continuous learning |
| **Human-in-loop** | `streamlit run scripts/demo_app.py` | Officer confirm/reject/correct/OOD |
| **Regression guard** | `python -m pytest tests/ -q && python scripts/eval_novel.py check-isolation` | Novel set not in training |

### 4.3 Decision thresholds (suggested — tune for your risk appetite)

| Metric | Investigate further | Pause investment talk |
|--------|---------------------|------------------------|
| Novel eval rubric avg | ≥ 0.75 | < 0.60 |
| Novel decision match rate | ≥ 0.65 | < 0.50 |
| Reliability (multi-draw variance) | Decreases after RLVR | Increases or flat |
| Officer override rate on pilot | < 40% on clear cases | > 60% |
| Parse failure rate on novel | < 5% | > 15% |

These numbers are **harness scores**, not legal accuracy. Calibrate with a privacy officer on 20+ redacted agency cases before any production claim.

### 4.4 What Layer B proves vs does not prove

| Proves | Does not prove |
|--------|----------------|
| The **workflow** is implementable on open weights | Tacit’s MCP or Scenario Designer is worth paying for |
| Rubric + LoRA + flywheel runs on Mac MLX | Nourish 390× / +145% replicates in your domain |
| You can hold out **novel** eval data from training | Tacit’s hosted RL beats your RLVR-lite without GPU bake-off |
| Expert feedback → retrain → promote is **auditable** | VPC security, SOC2, pricing ROI |

---

## 5. Layer C — Diligence questions for Tacit (before term sheet)

### 5.1 Method & evidence

- Provide **holdout methodology** for Nourish and Insurance benchmarks (train/eval split, rubric authorship, inter-rater agreement).
- Show **pass@1 vs worst-of-k** on the same scenario set before/after RLVR.
- How many **expert scenarios** minimum for a new domain (they cite ~106 for insurance)?
- Who owns **rubric gold** — customer or Tacit? Export format?
- How do you handle **“right answer, wrong reasoning”** in scoring (their docs say this is a failure)?

### 5.2 Product & lock-in

- **MCP** — which connectors are GA vs roadmap? Failure modes when Slack/Confluence incomplete?
- **Scenario Designer** — export to JSONL / open format or walled garden?
- **Model weights** — customer owns LoRA adapters? Base model license pass-through?
- **Flywheel data** — where do feedback events live? Can you run train-cycle outside their cloud?

### 5.3 Commercial & sovereignty (NZ)

- Deployment: **VPC regions**, data residency, sub-processors.
- Pricing: per-seat, per-scenario, per-training-run, inference token?
- **Sovereign AI** alignment with Kale Panoho article — NZ-built vs NZ-hosted vs NZ-data-only?
- Reference customer calls (Nourish, Otago Polytechnic) — allowed?

### 5.4 Risk register (investment committee)

| Risk | Severity | Mitigation |
|------|----------|------------|
| Marketing benchmarks don’t reproduce in your domain | High | Layer B novel eval + your redacted cases |
| Rubric gaming / shallow pattern match | High | Reasoning rubric fields + officer review |
| Expert scenario bottleneck | Medium | Budget workshop hours; MCP may not replace experts |
| MLX vs CUDA training gap | Medium | GPU bake-off for GRPO if RLVR is core value |
| Regulatory (privacy, health) | High | Assist-not-replace; human sign-off; no auto-compliance |
| Vendor concentration | Medium | Own rubrics + adapters in escrow |

---

## 6. File map (everything in this repo)

```text
tacit-sovereign/
  docs/
    investment-validation-pack.md     ← this document
    tacit-research-bibliography.md    ← 21 papers from methodology page
    validation-checklist.md           ← printable tick-list + commands
  archive/tacit/                      ← public Tacit snapshots
  experiments/nz-privacy-act-slm/       ← pillar mapping

sovereign-slm/
  data/novel_eval_cases.jsonl          ← 14 OPC cases, eval-only, not trained
  data/real_world_cases.jsonl         ← 12 OPC cases
  scripts/eval_novel.py               ← novel generalization eval
  scripts/replay_cases.py             ← regret / replay
  scripts/flywheel.py                 ← continuous learning
  src/sovereign_slm/reward.py         ← rubrics-as-rewards
  src/sovereign_slm/grpo_train.py     ← GRPO (CUDA)
```

---

## 7. Recommended 2-week validation sprint

| Day | Activity | Deliverable |
|-----|----------|-------------|
| 1–2 | Layer A reading + bibliography | 1-page method summary |
| 3–5 | Train baseline LoRA + synthetic eval | `latest_rag.json` |
| 6–7 | Novel + real-world OPC eval | `latest_novel.json`, replay report |
| 8–9 | Workshop: 15 redacted agency scenarios → `pilot_cases.jsonl` | Officer-labelled gold |
| 10 | RLVR-lite + one flywheel cycle | Before/after metrics |
| 11–12 | Optional: frontier API baseline on same rubrics | Cost/latency/accuracy table |
| 13–14 | Investment memo: go / no-go / pilot-only | IC deck |

---

## 8. Go / no-go framing

**Go to Tacit commercial pilot** if:

- Layer B novel eval meets your thresholds  
- Privacy officer agrees rubrics capture **reasoning**, not just labels  
- Tacit answers Layer C questions with exportable artifacts (not slides only)  

**Stay on sovereign-slm only** if:

- Novel eval is weak but synthetic is strong → **overfitting** risk  
- You cannot source 20+ expert-labelled scenarios → method untestable in your domain  

**Walk away** if:

- Tacit will not disclose benchmark methodology or let you export scenarios/rubrics  
- They conflate marketing case studies with guaranteed outcomes in regulated domains  

---

## Disclaimer

This pack supports **technical due diligence**, not legal or financial advice. Tacit trademarks and archived content belong to Tacit Intelligence. Not affiliated.

**Last updated:** 2026-07-02
