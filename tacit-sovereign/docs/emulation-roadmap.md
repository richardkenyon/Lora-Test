# Tacit emulation roadmap — research + codebase review

**Date:** 2026-07-02  
**Scope:** What we have in `tacit-sovereign` (research archive) + `sovereign-slm` (implementation) vs Tacit’s public method.  
**Audience:** Investment validation and next-build priorities.

---

## Executive summary

| Layer | Status |
|-------|--------|
| **Research captured** | Methodology, 21-paper bibliography, case studies, product docs archived; investment pack + checklist |
| **Method reproduced (~45%)** | Rubrics, SFT flywheel, officer HITL, RLVR-lite, optional GRPO, novel OPC eval |
| **Tacit differentiation not reproduced** | Interactive personas/hidden state, per-turn dense rewards, pass@k release science, hosted RL stack |
| **Benchmark claims** | Nourish / Insurance / HealthBench numbers **not** validated — need your officer gold |

**Verdict:** You can falsify Tacit’s **method** locally. You cannot validate Tacit’s **product ROI** without a pilot or their benchmark exports.

---

## What our research covers

| Asset | Location | Gap |
|-------|----------|-----|
| Public Tacit snapshots | `archive/tacit/` (11 URLs) | No product UI, MCP, customer data |
| Methodology + RLVR narrative | `archive/tacit/website/methodology.md` | Summary only; full bib in `docs/tacit-research-bibliography.md` |
| Investment validation pack | `docs/investment-validation-pack.md` | Complete for Layer A–C |
| Novel eval (14 OPC, never trained) | `sovereign-slm/data/novel_eval_cases.jsonl` | No published scores yet |
| Real-world eval (12 OPC) | `sovereign-slm/data/real_world_cases.jsonl` | Same |
| SunPork transfer matrix | `sovereign-slm/docs/research-transfer-sunpork.md` | Regret row outdated; “conformal” overstated |

---

## What the codebase implements (four pillars)

### Pillar 01 — Evaluations (~50% of Tacit public claim)

**Have:** Rubric scoring, synthetic holdout, replay/regret, journey flatten-eval, reliability sampling (`worst_case_avg`), novel + real-world sets, training isolation guards.

**Missing:** Scenario Designer, MCMC coverage, pass@k curves, cohort stats, **“wrong reasoning = fail”** hard gate, multi-turn elicitation with hidden facts, inter-rater κ on rubrics.

### Pillar 02 — Training (~35%)

**Have:** MLX LoRA SFT, flywheel merge (feedback + RLVR queue), RLVR-lite best-of-N → SFT, CUDA GRPO script (orphaned from flywheel), OOD curriculum boost.

**Missing:** Hosted training, CISPO/SDPO/DPO, multi-stage R1-style pipeline, **GRPO wired into promote loop**, per-turn rewards, expert-reviewed synthetic corpus (Nourish workflow).

### Pillar 03 — Deploy (~30%)

**Have:** Local MLX serve, RAG, registry + promote, Streamlit demo + trace, assist-not-replace guards.

**Missing:** VPC, multi-LoRA serving, cold-start SLA, audit-grade inference lineage.

### Pillar 04 — Continuous learning (~55%)

**Have:** Feedback events, ingest queue, train-cycle, promotion gates (synthetic rubric avg), dual review, OOD repeats.

**Missing:** Promotion on **novel** + **officer holdout**, reliability as gate, MCP-driven scenario refresh.

---

## Research papers → implementation map (priority)

| Priority | Paper | Action in sovereign-slm |
|----------|-------|-------------------------|
| P0 | Rubrics as Rewards | Extend rubrics; measure κ vs officers |
| P0 | Med-RLVR | Treat `novel_eval_cases.jsonl` as OOD benchmark; report before/after RLVR |
| P1 | DeepSeekMath / GRPO | Wire `train_grpo.py` into flywheel or document ablation |
| P1 | Does RL incentivize reasoning? | SFT vs +RLVR ablation on novel set |
| P1 | One Sample / data efficiency | Scenario-count learning curve |
| P2 | K2V | RAG ablation on novel eval |
| P2 | GRPO amplifies success / PEFT for RLVR | Tune GRPO group size; LoRA rank study |
| Defer | DPO, SDPO, AlphaEvolve, speculative decoding | Diligence questions only |

---

## Recommended emulation roadmap

### Phase 1 — Align rubrics with Tacit scoring philosophy ✅

Implemented in `sovereign-slm`:

- `scoring.py` — reasoning veto (correct decision + failed process checks → score 0)
- `adversarial_eval_cases.py` — 6 adversarial eval rows
- New rubric fields: `must_ask_before_decide`, `must_not_decide_without_ipp12_when_overseas`

### Phase 2 — Reliability science ✅

- `eval_reliability.py` — pass@1, pass@k rate, worst-of-k
- `scripts/eval_reliability.py`, `scripts/ablate_rlvr.py`
- Promotion gates in `promotion.py` + `configs/flywheel.yaml`

### Phase 3 — RLVR depth (partial)

- GRPO wired via `try_grpo_refinement()` in flywheel (`grpo.enabled: true` on CUDA)
- `scripts/ablate_rlvr.py` for SFT vs RLVR comparison from eval reports

### Phase 0 — Measure

```bash
python scripts/eval_baseline.py
python scripts/eval_baseline.py --skip-model   # export + isolation only
```

### Phase 4 — Scenario fidelity (3–6 weeks, high Tacit differentiation)

Tacit’s moat is **interactive environments**, not JSON one-shots.

| Task | Implementation hint |
|------|---------------------|
| **Hidden-fact schema** | `journey_scenarios.jsonl`: `hidden_facts`, `reveal_on_question` |
| **Multi-turn eval loop** | Model turn → env reveals matching facts → rubric per turn |
| **Minimal scenario designer** | Streamlit form: narrative + rubric → export JSONL |
| **Discovery metrics** | Rubric checks: “asked about overseas before IPP 12 decision” |

Start with privacy officer clarifying questions (IPP 3, IPP 12 agent vs discloser).

### Phase 5 — Officer gold + frontier baseline (ongoing)

| Task | Why |
|------|-----|
| 15–30 redacted agency scenarios | Only path to domain credibility |
| Frontier API on same rubrics | Test “small specialist beats large general” |
| 8B LoRA run | Align with Kale Panoho public 8B narrative |
| Cost/latency table | Sovereignty economics for IC |

### Defer (platform — validate via Tacit diligence, don’t build)

- MCP ingest from Confluence/Slack
- Hosted VPC / multi-LoRA inference
- Cohorts, persona library, Otago-style live hints UI
- HealthBench replication (wrong domain unless pivot)

---

## Doc / claim corrections

| File | Fix |
|------|-----|
| `research-transfer-sunpork.md` | Regret: implemented (`replay.py`); conformal → “confidence + multi-sample min” |
| `experiments/nz-privacy-act-slm/README.md` | Add: “~0.996 = synthetic only; see novel eval” |
| `demo-talk-track.md` | Explicit: no Scenario Designer / sessions / hosted infra |
| README “Tacit-style” | Always pair with “local POC” |

---

## Go / no-go for further Tacit emulation

| Signal | Action |
|--------|--------|
| Novel eval ≥0.75 rubric, ≥0.65 decision match | Continue Phase 1–3 |
| Novel ≪ synthetic | Fix overfitting before emulating more Tacit features |
| RLVR improves worst-of-k on novel | Strong support for Tacit training story |
| Officer κ low on rubrics | Fix rubric design before flywheel scale |
| Tacit won’t export scenarios/rubrics | Cap emulation at sovereign-slm; skip platform investment |

---

## Quick reference commands

See `docs/validation-checklist.md` and `docs/investment-validation-pack.md` §4.

**Critical path:**

```bash
python scripts/eval_novel.py check-isolation
python scripts/eval_novel.py run --max-samples 0
# Then Phase 1–3 as above
```

---

## Related docs

- [investment-validation-pack.md](./investment-validation-pack.md)
- [tacit-research-bibliography.md](./tacit-research-bibliography.md)
- [validation-checklist.md](./validation-checklist.md)
- [../experiments/nz-privacy-act-slm/README.md](../experiments/nz-privacy-act-slm/README.md)
