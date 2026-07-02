---
source_url: https://www.tacitintelligence.co/methodology
fetched_at: 2026-07-02T00:00:00+00:00
content_type: marketing
---

# Methodology — How AI Systems Learn

## Training spectrum

Prompt Engineering → Few-Shot → **SFT** → **RLHF** → **RLVR**

Less investment ← → More investment, more reliability

## Key insight

Training methods **multiply** each other. Illustrative stack:

- Foundation +40%
- + SFT +15% → 55%
- + RLHF +10% → 65%
- + RLVR +20% → 85%

## Where Tacit fits

"We generate the verification signal." Domain expert judgment → ground truth for RLVR.

Example verifier dimensions: discovery completeness, process quality, decision accuracy, scope compliance, outcome metrics.

## Reliability vs accuracy (RLVR)

- **Pass@k** — capability; base model catches up with retries
- **Worst-of-k** — reliability; RLVR holds score under repeated attempts
- RLVR converts "solves in 256 tries" → "solves reliably first try"

Compression view: narrows to reliable paths. Expansion view: when measuring reasoning correctness, capabilities expand at all k.

## RLHF vs RLVR

| RLHF | RLVR |
|------|------|
| Learn what people prefer | Learn what IS correct |
| Sounds expert-like | Verified against ground truth |
| Confidently wrong | Reliable accuracy |

## RLVR beyond math/code (cited on page)

- **Med-RLVR** — 3B, +8 pts OOD health benchmarks
- **K2V** — small model beats 72B on agriculture via knowledge-to-verification
- **Rubrics as Rewards** — +31% relative on HealthBench

## Selected literature (as listed publicly)

Full table with arXiv links and local test mapping: **[../../docs/tacit-research-bibliography.md](../../docs/tacit-research-bibliography.md)**.

Summary: DeepSeek-R1, DeepSeekMath (GRPO), Tulu 3, Yue et al. NeurIPS 2025, Med-RLVR, K2V, Rubrics as Rewards, DPO, SDPO, Qwen3 technical report, GRPO amplification proof, AlphaEvolve, speculative decoding, LoRA-for-RLVR papers — **21 papers total** on live methodology page (2026-07-02).

## Closing line

"The method is public. The signal is yours."
