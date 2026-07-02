# tacit-sovereign

Public reference archive for **[Tacit Intelligence](https://www.tacitintelligence.co/)** plus our **local sovereign SLM experiment** — a NZ Privacy Act 2020 triage model built on their published methodology (scenarios, rubrics, SFT, flywheel), implemented without their proprietary platform.

## Investment / due diligence (start here)

Validate Tacit’s **public method** before commercial investment:

| Document | Purpose |
|----------|---------|
| **[docs/investment-validation-pack.md](docs/investment-validation-pack.md)** | Full 3-layer validation model, thresholds, IC questions |
| **[docs/tacit-research-bibliography.md](docs/tacit-research-bibliography.md)** | All 21 papers from [methodology page](https://www.tacitintelligence.co/methodology) |
| **[docs/emulation-roadmap.md](docs/emulation-roadmap.md)** | Research + codebase review; phased emulation priorities |
| **[docs/validation-checklist.md](docs/validation-checklist.md)** | Printable tick-list + `sovereign-slm` commands |

**Short answer:** We did **not** implement every paper on their methodology page. We **did** build enough of the **eval → SFT → RLVR → flywheel** loop to test whether the approach generalizes on **novel OPC cases** (`sovereign-slm/data/novel_eval_cases.jsonl`) that are **never trained on**.

## What's in here

| Path | Contents |
|------|----------|
| `archive/tacit/` | Markdown snapshots of public website, docs, and Kale Panoho's sovereign-AI article |
| `experiments/nz-privacy-act-slm/` | How our experiment maps to Tacit's four pillars |
| `../sovereign-slm/` | **Implementation repo** — train, eval, serve, flywheel (sibling directory) |

## Did we "rip" the website?

**No full rip.** We archived **11 public URLs** (marketing pages, product docs, one LinkedIn article) as markdown with source links and fetch dates. We did **not** capture:

- Tacit MCP server or Scenario Designer (product, not public source)
- Hosted training / deployment infrastructure
- Customer scenario libraries or PHI
- Images, fonts, or front-end assets

See `archive/tacit/manifest.yaml` for the exact list.

## Tacit's published stack (from their site)

```text
Discovery → Learn → Present → Build → Deploy → (Deploy feeds back into Learn)
```

Four pillars: **Evaluations → Hosted Training → Deployment → Continuous Learning**

Our experiment implements a **local, open-weight analogue**:

| Tacit pillar | Public description | Our experiment (`sovereign-slm`) |
|--------------|-------------------|----------------------------------|
| **01 Evaluations** | Scenario Designer, rubrics, variance / MCMC sampling | `rubrics.jsonl`, `replay_cases.py`, `evaluate_reliability()` |
| **02 Training** | SFT + GRPO / RLVR on open models | MLX LoRA SFT + **RLVR-lite** (`rlvr_collect.py`); native GRPO not on MLX |
| **03 Deployment** | LoRA hot-swap, VPC inference | Local MLX `serve.py` + Streamlit demo; registry + active adapter |
| **04 Continuous learning** | OOD capture, adaptive curriculum, promote on eval | `review.py`, demo officer panel, `flywheel.py`, `holdout.jsonl` |

## Quick start (SLM experiment)

The runnable code lives in the sibling repo:

```bash
cd ../sovereign-slm
python3 -m venv .venv && source .venv/bin/activate
pip install -e .

python scripts/generate_synthetic.py --train 1000 --valid 150 --test 150
python scripts/train_lora_mlx.py --config configs/qwen3_lora.yaml
python scripts/evaluate.py --adapter outputs/adapters --max-samples 50
python scripts/serve.py                    # deploy + capture feedback
streamlit run scripts/demo_app.py          # demo + officer review panel
python scripts/replay_cases.py data/feedback/holdout.jsonl
python scripts/rlvr_collect.py --draws 4 --min-reward 0.85
python scripts/flywheel.py train-cycle     # learn → verify → candidate
python scripts/flywheel.py promote --run-id run-YYYYMMDD-HHMMSS
```

See `experiments/nz-privacy-act-slm/README.md` for the full mapping and gaps.

## Refresh public archive

```bash
cd tacit-sovereign
pip install httpx pyyaml
python scripts/mirror_tacit_public.py
```

## References

- [Tacit Intelligence](https://www.tacitintelligence.co/)
- [Tacit docs](https://docs.tacitintelligence.co/)
- [Methodology — RLVR spectrum](https://www.tacitintelligence.co/methodology)
- [Kale Panoho — Sovereign AI in NZ (LinkedIn)](https://www.linkedin.com/pulse/sovereign-ai-can-built-right-here-nz-fraction-cost-kale-panoho-0cwwf/)

## Disclaimer

Decision-support only — not legal advice. Archive snapshots are for research; all trademarks and content belong to their respective owners.
