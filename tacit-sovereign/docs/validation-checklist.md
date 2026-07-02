# Tacit approach — validation checklist

Print or copy this list. Tick each item; attach command output or screenshots to your investment memo.

**Repos:** `tacit-sovereign` (archive + docs) · `sovereign-slm` (runnable experiment)

---

## A. Public material captured

- [ ] Read archived methodology snapshot — `archive/tacit/website/methodology.md`
- [ ] Read decision-task scoring rules — `archive/tacit/docs/scenario-types-decision-tasks.md`
- [ ] Read Nourish + Otago case studies — `archive/tacit/website/case-studies*.md`
- [ ] Skim full bibliography — `docs/tacit-research-bibliography.md` (21 papers)
- [ ] Refresh live site if stale — `python scripts/mirror_tacit_public.py`

---

## B. Environment ready

```bash
cd sovereign-slm
source .venv/bin/activate   # create if needed
pip install -e ".[dev,demo]"
python -m pytest tests/ -q
```

- [ ] All tests pass (expect 37+)
- [ ] Legal corpus present — `data/legal/corpus.jsonl`
- [ ] Adapter trained — `outputs/adapters/` or run train step below

---

## C. Baseline train + synthetic eval (Tacit pillar 01 + 02)

```bash
python scripts/generate_synthetic.py --train 1000 --valid 150 --test 150
python scripts/train_lora_mlx.py --config configs/qwen3_lora.yaml
python scripts/evaluate.py --adapter outputs/adapters --max-samples 50
```

- [ ] Synthetic rubric avg recorded: _______
- [ ] Decision match rate recorded: _______
- [ ] Output saved: `outputs/eval_runs/latest_rag.json`

---

## D. Novel generalization (never trained — **investment-critical**)

```bash
python scripts/eval_novel.py export
python scripts/eval_novel.py check-isolation
python scripts/eval_novel.py run --max-samples 0
python scripts/replay_cases.py data/novel_eval_cases.jsonl \
  --report outputs/replay/novel_report.json
```

- [ ] Isolation check passed (novel ∉ train/rubrics)
- [ ] Novel rubric avg: _______
- [ ] Novel decision match: _______
- [ ] Replay regret summary reviewed

---

## E. Real-world OPC eval (12 cases)

```bash
python scripts/evaluate.py --data data/real_world_cases.jsonl --max-samples 12
```

- [ ] Real-world avg: _______
- [ ] Compared to novel set (gap = overfitting signal if synthetic >> novel)

---

## F. Reliability / variance (Tacit worst-of-k narrative)

```bash
python scripts/flywheel.py train-cycle   # includes reliability block in eval_report
# Or multi-sample manual eval on 10 scenarios
```

- [ ] `reliability` section in `outputs/runs/*/eval_report.json` reviewed
- [ ] Multi-draw variance noted: _______

---

## G. RLVR + flywheel (Tacit pillar 02 + 04)

```bash
python scripts/rlvr_collect.py --draws 4 --min-reward 0.85 --max-samples 20
python scripts/flywheel.py status
python scripts/flywheel.py train-cycle
python scripts/flywheel.py promote --run-id <id>   # if gates pass
```

- [ ] RLVR queue rows collected
- [ ] Post-flywheel eval vs baseline: _______
- [ ] Promotion gate documented (min 0.90 in `configs/flywheel.yaml`)

---

## H. Human-in-the-loop (Tacit operator model)

```bash
streamlit run scripts/demo_app.py
# CLI: python scripts/serve.py then review flow
```

- [ ] Officer can confirm / reject / correct / OOD
- [ ] Feedback lands in `data/feedback/events.jsonl`
- [ ] Override rate on 5 demo scenarios: _______

---

## I. Your domain gold (required before trusting any vendor)

- [ ] 15–30 **redacted** agency scenarios in `data/templates/pilot_cases.jsonl`
- [ ] Labelled by privacy officer (not model)
- [ ] Imported to holdout only — **not** train:

```bash
python scripts/import_replay_cases.py data/templates/pilot_cases.jsonl
python scripts/replay_cases.py data/feedback/holdout.jsonl
```

- [ ] Do **not** import `novel_eval_cases.jsonl` or `real_world_cases.jsonl` into holdout for training paths (blocked by design for novel)

---

## J. Optional frontier baseline

Same rubrics, API model (GPT/Claude/etc.) on 20 novel + pilot cases:

- [ ] Frontier rubric avg: _______
- [ ] Specialist LoRA rubric avg: _______
- [ ] Latency / cost per triage: _______

---

## K. Questions answered before investment call

- [ ] Nourish benchmark methodology documented by Tacit?
- [ ] Minimum expert scenario count for our domain?
- [ ] Rubric + adapter export ownership?
- [ ] MCP connector list and failure modes?
- [ ] Pricing model and VPC data residency?
- [ ] Reference customer call scheduled?

---

## L. Decision

| Outcome | Criteria met |
|---------|----------------|
| ☐ **Proceed to Tacit pilot** | D + I pass; K partially answered |
| ☐ **Extend sovereign-slm only** | Method works; platform value unproven |
| ☐ **Defer** | Cannot source officer gold set |
| ☐ **No-go** | Novel eval fails; vendor opaque on benchmarks |

**Signed off:** _________________ **Date:** _________
