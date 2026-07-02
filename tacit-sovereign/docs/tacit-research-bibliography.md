# Tacit methodology — cited research bibliography

**Source:** [tacitintelligence.co/methodology](https://www.tacitintelligence.co/methodology) — “Cited Research” section (public, archived 2026-07-02).

Tacit’s thesis: **RLVR (reinforcement learning with verifiable rewards)** + **domain rubrics** beats scale-only frontier models for expert-judgment tasks. These papers are the public intellectual scaffolding — not proof their product works in *your* domain.

## How to use this table

| Column | Meaning |
|--------|---------|
| **Tacit use** | Why their marketing cites it |
| **We can test locally?** | Whether `sovereign-slm` implements enough to probe the idea |
| **Investment relevance** | What to ask Tacit if this paper is central to their pitch |

| # | Paper | arXiv | Tacit use | Local test (`sovereign-slm`) | Ask Tacit |
|---|-------|-------|-----------|------------------------------|-----------|
| 1 | **DeepSeek-R1:** Incentivizing Reasoning Capability in LLMs via RL | [2501.12948](https://arxiv.org/abs/2501.12948) | RLVR on reasoning; pass@1 gains | Partial — RLVR-lite + CUDA GRPO script | Do you run multi-stage cold-start + RL like R1, or rubric-only GRPO? |
| 2 | **DeepSeekMath:** Pushing the Limits of Mathematical Reasoning | [2402.03300](https://arxiv.org/abs/2402.03300) | **GRPO** origin story | Partial — `train_grpo.py` (CUDA) | Which GRPO variant (group size, KL, reward norm)? |
| 3 | **Tulu 3:** Pushing Frontiers in Open LM Post-Training | [2411.15124](https://arxiv.org/abs/2411.15124) | Open post-training stack | No — we use Qwen3 + MLX, not Tulu pipeline | Model family roadmap — Gemma 4 vs Qwen3? |
| 4 | **Does RL Really Incentivize Reasoning Beyond the Base Model?** (Yue et al.) | [2504.13837](https://arxiv.org/abs/2504.13837) | Skepticism / capability boundary | Partial — compare base vs adapter vs +RLVR on novel eval | Show pass@k vs worst-of-k on *your* holdout |
| 5 | **RLVR Implicitly Incentivizes Correct Reasoning** | [2506.14245](https://arxiv.org/abs/2506.14245) | Process-level reward signal | Partial — rubrics score reasoning fields, not chain-of-thought | Do you reward intermediate turns or final JSON only? |
| 6 | **The RLVR Reasoning Capability Boundary** | [2510.04028](https://arxiv.org/abs/2510.04028) | Shrinkage vs expansion under RL | No — needs controlled ablation study | Pre/post RLVR on OOD scenarios — expansion or shrinkage? |
| 7 | **Med-RLVR** | [2502.19655](https://arxiv.org/abs/2502.19655) | Domain RLVR (health); small model wins OOD | Analog — NZ privacy novel eval (different domain) | Closest public analog to non-math RLVR — ask for health-style numbers in *your* domain |
| 8 | **K2V:** Knowledge-to-Verification for RLVR | [2605.18261](https://arxiv.org/abs/2605.18261) | Agriculture; knowledge → verifier | Partial — legal RAG + rubric verifier | Is verification rubric-only or knowledge-graph + rubric? |
| 9 | **Rubrics as Rewards** | [2507.17746](https://arxiv.org/abs/2507.17746) | **Core Tacit mechanism** — non-binary rewards | **Yes** — `scoring.py`, `reward.py`, GRPO reward | Request rubric schema + inter-rater κ from a pilot |
| 10 | **Direct Preference Optimization (DPO)** | [2305.18290](https://arxiv.org/abs/2305.18290) | Preference learning without reward model | No DPO trainer | Do you use DPO before/after RLVR? |
| 11 | **Reinforcement Learning via Self-Distillation** | [2601.20802](https://arxiv.org/abs/2601.20802) | SDPO family | No | CISPO/SDPO on their site — which do you ship? |
| 12 | **Restoring the Sweet Spot: Pass-Rate Weighted Self-Distillation** | [2605.27765](https://arxiv.org/abs/2605.27765) | SDPO variant | No | Same as above |
| 13 | **Qwen3 Technical Report** | [2505.09388](https://arxiv.org/abs/2505.09388) | Base model family | **Yes** — Qwen3-1.7B-4bit + LoRA | Confirm target models for NZ sovereign deploy |
| 14 | **GRPO Amplifies Success Probability** | [2503.06639](https://arxiv.org/abs/2503.06639) | Theoretical justification for GRPO | Partial — GRPO script exists | Group size, baseline KL, stability on small models |
| 15 | **Absolute Zero** | [2505.03335](https://arxiv.org/abs/2505.03335) | Zero-data RLVR | No | Marketing vs production — do you need expert scenarios first? (**Yes for privacy**) |
| 16 | **One Sample to Rule Them All** | [2601.03111](https://arxiv.org/abs/2601.03111) | Extreme data efficiency | Partial — Nourish claims ~106 scenarios | Minimum expert scenarios for your domain? |
| 17 | **Evaluating Parameter Efficient Methods for RLVR** | [2512.23165](https://arxiv.org/abs/2512.23165) | LoRA + RLVR compatibility | **Yes** — MLX LoRA + GRPO path | LoRA rank, which layers, any RL-specific PEFT rules |
| 18 | **Learning Rate Matters: Vanilla LoRA May Suffice** | [2602.04998](https://arxiv.org/abs/2602.04998) | LoRA tuning simplicity | **Yes** — standard LoRA configs | Hyperparameter search — automated or hand-tuned? |
| 19 | **AlphaEvolve** | [2506.13131](https://arxiv.org/abs/2506.13131) | Agentic discovery | No | Out of scope unless they pitch “auto scenario design” |
| 20 | **Efficiently Scaling Transformer Inference** | [2211.05102](https://arxiv.org/abs/2211.05102) | Serving economics | No — local MLX only | VPC latency/cost model; multi-LoRA serving |
| 21 | **Speculative Decoding** | [2211.17192](https://arxiv.org/abs/2211.17192) | Inference speed | No | ≤3s cold start claim — architecture? |

## Papers that matter most for *your* validation

If you only read five before a Tacit conversation:

1. **Rubrics as Rewards** — their stated core for non-math domains  
2. **Med-RLVR** — closest public “judgment domain” RLVR story  
3. **DeepSeekMath / GRPO** — training algorithm they name-check  
4. **Does RL Really Incentivize…** — ask them to defend against this on your holdout  
5. **One Sample / data efficiency** — ties to Nourish “106 scenarios” narrative  

## What we did **not** pull into training code

None of these papers are “trained on” in `sovereign-slm`. They inform **architecture choices** (LoRA, GRPO, rubric reward). Novel eval cases come from **NZ OPC public case notes**, not this bibliography.

## Refresh

Re-scrape methodology if Tacit updates the list:

```bash
cd tacit-sovereign && python scripts/mirror_tacit_public.py
```

Compare against this file; add rows for new arXiv IDs.
