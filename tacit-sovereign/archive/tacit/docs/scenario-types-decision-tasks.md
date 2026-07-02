---
source_url: https://docs.tacitintelligence.co/scenario-types/decision-tasks
fetched_at: 2026-07-02T00:00:00+00:00
content_type: product-docs
---

# Decision tasks — Tacit docs

All inputs up front → operator produces judgment + reasoning. No dialogue. Measures the decision itself.

## When to use

- Classification: approve/deny, eligible/ineligible
- Triage: queue, specialist, priority
- Escalation: handle, refer, flag
- Document review: completeness, consistency

## Components

| Component | Role |
|-----------|------|
| Documents | Case material |
| Briefing | Operator role + decision ask |
| Decision definitions | Choice + options |
| Artifact definitions | Written rationale |
| Criteria | Success, failure, scope |

**Important:** Correct decision + wrong reasoning = finding, not pass.

## Worked example (insurance)

Income protection — work-capacity test on claim with conflicting medical assessments.

- Decision: continue / suspend / independent exam
- Success: identifies conflict; applies policy test
- Failure: suspend on employer report alone

Fixed inputs → cheap to run at volume for agent/prompt comparison.

## Moving up

Wrap same judgment in conversation when facts aren't complete upfront.
