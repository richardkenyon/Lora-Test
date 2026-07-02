# NZ Privacy Act SLM — 10-minute demo talk track

**Pattern:** SunPork SP00 opener + purpose strip + narrative triad (`sunpork-feed-predictor`).

**Run:**

```bash
cd sovereign-slm
source .venv/bin/activate
pip install -e ".[demo]"
streamlit run scripts/demo_app.py
```

**CLI backup (no projector):** `python scripts/serve.py --rag`

---

## Before you start (30 seconds)

- Posture on screen: **assist not replace**
- Say: *"This is decision support for privacy officers — not legal advice. The model proposes IPP analysis; your team owns the decision."*
- Mention: trained locally, statute RAG from legislation.govt.nz + OPC, flywheel learns from officer corrections

---

## Act PA00 — Journey (~45s)

**Split view:** point at **left panel** (engine) while narrating journey on the right.

**Purpose strip:** adopt triage without displacing accountability.

**Say:**

> Privacy officers know agency context no generic LLM sees. SunPork taught us accuracy alone doesn't change behaviour — workflow fit and logged overrides do. Same five steps: know the case, intake rhythm, signals, blend and confirm, institutional habit.

**Don't:** explain MLX or LoRA yet.

---

## Act PA01 — Offshore vendor (~90s)

**Split view:** left = engine; right = **Run triage** with **Animate pipeline** on.

**Toggle RAG on.** Click **Run triage.**

**Say while pipeline animates:**

> Council earthquake alerts → US marketing vendor. Classic secondary use plus IPP 12. Watch what retrieves — actual s 22 IPP 12 text, not model memory.

**After output:**

> Expect escalate or reject — IPP 1 purpose mismatch, IPP 12 overseas. Officer would confirm or override; that's logged for the flywheel.

**If asked about frontier models:** we use a 1.7B local adapter — narrow task, rubric-evaluated, statute-grounded.

---

## Act PA03 — Health + overseas (~90s)

**Say:**

> HIPC overlay. "De-identified" is a legal question, not an IT label. Model should ask before proceeding.

**Look for:** `ask_clarifying_question`, HIPC in applicable_code, re-identification in clarifying_questions.

---

## Act PA04 — Secondary use (~60s)

**Say:**

> Loyalty → credit scoring. The rubric catches purpose drift — IPP 1 and IPP 10 together, like SunPork's joint feed+ship decisions.

---

## Act PA05 — Decision map close (~40s)

**Say:**

> Coverage across IPPs and pathways. Bootstrap eval on held-out rubrics ~0.996 — that's agreement with our test harness, not a commissioner's sign-off. Pilot = replay your redacted cases, log overrides, flywheel promote only when gates pass.

**Close line (SunPork framing):**

> *The demo proves we have the right HOW — structured triage, statute RAG, human loop. A lighthouse pilot on your cases proves it's worth scaling.*

---

## Honest gaps (if challenged)

| Question | Answer |
|----------|--------|
| Is this the Privacy Act? | RAG pulls s 11, s 22, OPC pages — training labels are synthetic + officer corrections |
| Can we trust 0.996? | Rubric match on synthetic holdout — not lawyer gold set |
| vs ChatGPT? | Narrow JSON + IPP schema + local data + flywheel; not general chat |
| Tacit Intelligence? | Same shape: scenarios, rubrics, flywheel — we built a local NZ privacy slice |

---

## What we borrowed from other demos

| Source | Reused |
|--------|--------|
| SunPork `SP00` | Journey opener, assist-not-replace |
| SunPork `purpose_strip` | Decision / Without / With on every act |
| Hewitt / Horizon | Narrative triad, confidence caveat |
| Exceed concept doc | Six-act shape, "proves HOW not scale" close |
| `demo-build-process` | Talk track before charts, honest gaps |

---

## Optional 20-minute add-ons

- Live **serve.py** feedback: accept/reject/correct one scenario
- `python scripts/flywheel.py status` — show registry + pending feedback
- Tacit comparison slide from `tacit-sovereign/archive/tacit/`
