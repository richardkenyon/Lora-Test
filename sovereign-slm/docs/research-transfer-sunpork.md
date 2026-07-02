# Cross-domain research transfer — SunPork → NZ Privacy Act SLM

**Purpose:** What to reuse from `sunpork-feed-predictor` human/machine decision research in this repo.

**Canonical SunPork sources:**

| File | Borrow |
| --- | --- |
| `domains/sunpork/docs/human-decision-producer-journey.md` | Five-step journey, product rules |
| `domains/sunpork/docs/research-and-people-one-pager.md` | “Meet you where you are” consulting frame |
| `domains/sunpork/docs/research-basis-money-on-the-table.md` | Counterfactual regret, killer table shape |
| `domains/hewitt/docs/cross-domain-research-transfer.md` | Transfer matrix pattern |
| `docs/horizon-farms-modelling-research-foundation.md` | MREQ output contracts, evidence tiers |
| `docs/horizon-farms-human-decision-journey.md` | Partial-data + override language |

---

## Transfer matrix

| Prior work | Transfer? | Privacy SLM use | Where in repo |
| --- | --- | --- | --- |
| **Assist-not-replace journey** | ✅ Yes | Core posture for all scenarios | `decision_support.py`, `human-decision-privacy-officer-journey.md` |
| **Five-step journey** | ✅ Yes | Privacy officer workflow | Same |
| **Manager/farmer override logged** | ✅ Yes | Flywheel feedback events | `feedback.py`, `serve.py` |
| **Confidence + multi-sample min** | ✅ Pattern | `confidence` + reliability eval (not conformal prediction) | `schemas.py`, `eval_reliability.py` |
| **Counterfactual regret** | ✅ Yes | Pilot replay of past decisions | `replay.py`, `scripts/replay_cases.py` |
| **Descriptive → prescriptive ladder** | ✅ Yes | Intake maturity narrative | Journey doc |
| **Joint optimisation (Pomar)** | ✅ Pattern | IPP 10+11+12 joint analysis | `scenario_catalog.py` multi-IPP scenarios |
| **Data quality > IoT sprawl** | ✅ Yes | Legal corpus before bigger model | `fetch_legal_corpus.py`, RAG |
| **Evidence tiering T1/T2/T3** | ✅ Yes | legislation= T1, OPC= T1/T2, catalog= T3 | `data/legal/README.md` |
| **Killer table ($ left on table)** | ⚠️ Adapt | “Decisions that would have escalated earlier” table | Pilot workshop |
| **FCR / ship-day ML** | ❌ No | Wrong domain | — |
| **PigStressNet / barn twin** | ❌ No | Wrong domain | — |
| **Tacit scenario designer UI** | ⚠️ Pattern only | Decision tasks + rubrics | `scenario_catalog.py` |

---

## Unit-of-value translation

| Domain | Unit of regret | Decision unit |
| --- | --- | --- |
| **SunPork** | $/pig-day feed + ship timing | Ship day, ration, heat |
| **Alliance** | $/carcass cut allocation | Cut spec, line speed |
| **Horizon** | $/mob-week margin | Feed wedge, drought tier |
| **Privacy SLM** | **Risk exposure + officer time + rework** | Proceed / ask / escalate / reject; IPP pathway |

Illustrative regret (workshop only):

`regret ≈ P(commissioner inquiry | wrong decision) × remediation cost + officer hours reworked`

Do not put dollar figures in the model output without agency-specific calibration.

---

## MREQ contracts (Horizon → privacy)

| Horizon MREQ | Privacy adaptation | Status |
| --- | --- | --- |
| MREQ-01 Output + uncertainty + confidence | `TriageOutput.confidence`, clarifying questions | ✅ |
| MREQ-02 Data quality / lineage | Legal RAG `citations` in `TriageResult` | ✅ RAG |
| MREQ-03 Trigger policy | `risk_level` + IPP 12 unknown → escalate | ✅ rubric |
| MREQ-04 Fallback when low confidence | `decision_support.conservative_fallback()` | ✅ serve |
| MREQ-05 Adoption = UX success | Journey doc + override logging | ✅ partial |

---

## Presenter one-liner

*“Same decision-support discipline as our SunPork work — assist-not-replace, logged overrides, honest data — applied to NZ Privacy Act triage with statute-grounded RAG and a Tacit-style flywheel.”*
