---
source_url: https://www.linkedin.com/pulse/sovereign-ai-can-built-right-here-nz-fraction-cost-kale-panoho-0cwwf/
fetched_at: 2026-07-02T00:00:00+00:00
content_type: public-article
author: Kale Panoho (Tacit Intelligence)
---

# Sovereign AI Can Be Built Right Here In NZ For A Fraction Of The Cost

*Public LinkedIn article by Kale Panoho — archived summary. Full article at source_url.*

## Headline result (HealthBench hard subset)

| Model | Accuracy (public claim) |
|-------|-------------------------|
| Tacit 8B SLM | **96.5%** |
| Opus 4.6 | 18.1% |
| Sonnet 4.6 | 26.3% |
| Haiku 4.5 | 31.2% |
| Qwen3-8B base | 2.9% |

## Cost claims

- Training: **<28 hours**, **~US$40** on single L40S GPU
- Inference at 1M queries/month: **~US$300** vs Sonnet **~US$12,500** / Opus **~US$20,900**
- Synthetic training data: **1,046 cases** (Reddit AskDocs, Mayo QA + proprietary synthesis)

## Base model

**Qwen3-8B** open weights.

## Reliability (worst-of-k stress test)

Tacit model: 96.5% → 72.4% after 16 rounds. Frontier models "collapse catastrophically" (Haiku 31.2% → 2.6%).

## Why frontier models struggle (author analysis)

1. Helpfulness bias → answer without clarifying (HealthBench rewards restraint)
2. More capable models more confident → less willing to stop for questions
3. Provider guardrails block valid clinical questions (Opus 4.6 skipped 10.8%)

## Methodology pointer

Scenario design + **reinforcement learning environment** (not imitation alone). RLVR details via DM (not fully public in article).

## Sovereignty argument

Specialized on-prem/onshore models for PII/PHI; avoid dependency on foreign labs pulling models (Claude Mythos, ChatGPT vetting examples cited).

## Relation to our experiment

We reproduce the **shape** (scenarios + rubrics + SFT + flywheel) on **NZ Privacy Act triage** with **Qwen3-1.7B** locally — not HealthBench, not their proprietary RL pipeline.

Implementation: `../../sovereign-slm`
