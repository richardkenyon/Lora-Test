# NZ Privacy Act triage — Human decision-making & the privacy officer journey

**Design principle (from SunPork):** *Take privacy officers and legal reviewers on the journey — they know the agency context; we must leverage **their judgement and the statute** together.*

Adapted from `sunpork-feed-predictor/domains/sunpork/docs/human-decision-producer-journey.md` and `docs/horizon-farms-human-decision-journey.md`.

---

## What the cross-domain research says

| Theme | SunPork / Horizon evidence | Implication for privacy triage |
| --- | --- | --- |
| Adoption is workflow-bound, not accuracy-bound | SP-REF-101; HF-REF-101 — accuracy alone does not change behaviour | Slot into **existing** privacy intake / PIA rhythm, not a parallel “AI project” |
| Trust = explainability + override, not score | HF-REF-102, HF-REF-108 | Show IPPs, pathway, **legal RAG citations**, and fast override in `serve.py` |
| Partial data is normal | HF-REF-101, HF-REF-109, HF-REF-110 | `ask_clarifying_question` and `missing_information` are first-class outputs |
| Joint levers beat single-IPP silos | Pomar et al. — joint feed + ship optimisation | Analyse **IPP 1 + 10/11 + 12** together on secondary use / offshore scenarios |
| Counterfactual regret opens pilots | Alliance / SunPork “money on the table” | Replay **past agency decisions** vs model triage — gap = training signal |
| Pilot before network scale | SunPork IoT roadmap, flywheel promote gates | Bootstrap SFT → flywheel only after eval gates; no big-bang rollout |
| Data quality > model sprawl | SunPork stress-test — label noise hurts most | **Legal corpus quality** and officer corrections matter more than bigger base models |

---

## Five-step journey (privacy officer)

1. **Know the case** — Tacit context: collection purpose, systems, prior advice, sector code (HIPC?). The system must not pretend this does not exist.
2. **Intake rhythm** — PIAs, legal escalation, procurement review. ML slots in here, not as a side dashboard.
3. **Signals arrive** — IPP map, pathway, IPP 12 gateway, risk band, retrieved statute excerpts (RAG). Highest adoption risk: officers feel second-guessed.
4. **Blend & confirm** — Officer confirms or overrides; disagreement logged (`data/feedback/events.jsonl`) for flywheel.
5. **Institutional habit** — Approved patterns and corrections compound; promoted adapters reflect agency reality.

---

## Product rules (non-negotiable)

Encoded in `src/sovereign_slm/decision_support.py`:

| Rule | Implementation |
| --- | --- |
| **Assist, not replace** | Decisions are `ask` / `proceed_with_controls` / `escalate` / `reject` — never “lawful” |
| **Confidence visible** | `confidence`, `missing_information`, `clarifying_questions` in JSON |
| **Inspection before automation** | High risk + IPP 12 unknown → escalate; low confidence downgrades `proceed` |
| **Officer override** | `serve.py` and Streamlit demo — accept / reject / correct + optional `OverrideReason` |
| **Pilot before scale** | `flywheel.py promote` gates on rubric avg |
| **Ground in primary law** | `fetch_legal_corpus.py` + `--rag` at inference |

---

## Descriptive → predictive → prescriptive (privacy analogue)

| Level | Typical agency today | With sovereign-slm pilot |
| --- | --- | --- |
| **Descriptive** | “We use IPPs” in policy PDFs | Same |
| **Predictive** | Officer recalls IPP 12 from training | Model proposes IPP set + pathway with citations |
| **Prescriptive** | Officer decides in meeting | **Bands + draft triage** in review; officer confirms or overrides |

---

## Counterfactual regret (pilot shape)

From SunPork `research-basis-money-on-the-table.md`:

> *Here is what the agency actually decided — here is what triage would have recommended on the same facts — here is the gap in IPP coverage or escalation timing.*

**Pilot output (illustrative):**

> March 2025: marketing reuse of civil-defence contact list. **Actual:** proceeded without IPP 10 review. **Model + officer:** `reject_or_redesign` — IPP 1 purpose mismatch. **Gap:** secondary-use risk caught earlier.

Populate from real case logs in a workshop — not from synthetic rubrics alone.

---

## Scenario mapping

| Privacy decision | Catalog scenario theme | How experience + data show up |
| --- | --- | --- |
| Secondary use / marketing | IPP 1 + IPP 10 | Officer confirms original purpose vs proposed use |
| Overseas vendor | IPP 12 + s 11 agent | Officer confirms agent vs discloser; RAG pulls s 11, IPP 12 |
| Access request | IPP 6 | Officer confirms systems scope and Part 4 exemptions |
| Health + research | HIPC overlay | Officer confirms de-identification and re-identification risk |
| Low-confidence model | Any | `conservative_fallback()` → ask or escalate |

---

## Suggested path (low risk)

1. **Workshop (half day)** — walk journey + 3 live scenarios with RAG on.
2. **Corpus refresh** — `python scripts/fetch_legal_corpus.py`.
3. **Officer replay pilot (4–8 weeks)** — 20–50 real (redacted) scenarios; log accept/reject/correct.
4. **Flywheel cycle** — ingest → train-cycle → promote only if rubric + officer acceptance improve.

---

*SunPork sources: `domains/sunpork/docs/human-decision-producer-journey.md`, `research-and-people-one-pager.md`, `research-basis-money-on-the-table.md`. Horizon: `docs/horizon-farms-modelling-research-foundation.md` §4–5.*
