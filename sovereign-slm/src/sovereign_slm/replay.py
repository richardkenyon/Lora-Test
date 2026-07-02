"""Batch replay of redacted agency cases — counterfactual regret reporting."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sovereign_slm.reward import rubric_reward, rubric_reward_detail
from sovereign_slm.schemas import Decision, Rubric, TriageOutput


@dataclass
class ReplayCase:
    case_id: str
    input: str
    expected: TriageOutput
    rubric: Rubric
    actual_decision: Decision | None = None
    notes: str = ""


@dataclass
class ReplayOutcome:
    case_id: str
    input: str
    expected_decision: Decision
    predicted: TriageOutput | None
    raw: str
    rubric_score: float
    decision_match: bool
    actual_decision: Decision | None = None
    regret: str | None = None
    checks: dict[str, float | bool] = field(default_factory=dict)
    notes: str = ""


def load_replay_cases(path: Path) -> list[ReplayCase]:
    cases: list[ReplayCase] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row.get("case_id") or row.get("id") or f"case-{len(cases) + 1:03d}"
        actual_raw = row.get("actual_decision")
        actual = Decision(actual_raw) if actual_raw else None
        cases.append(
            ReplayCase(
                case_id=case_id,
                input=row["input"],
                expected=TriageOutput.model_validate(row["expected"]),
                rubric=Rubric.model_validate(row["rubric"]),
                actual_decision=actual,
                notes=row.get("notes", ""),
            )
        )
    return cases


def _regret_label(
    actual: Decision | None,
    predicted: Decision | None,
    expected: TriageOutput,
) -> str | None:
    if actual is None or predicted is None:
        return None
    if actual == predicted.decision:
        return "aligned"
    if actual == expected.decision and predicted.decision != expected.decision:
        return "model_missed_officer_gold"
    if predicted.decision == expected.decision and actual != expected.decision:
        return "agency_gap_vs_rubric_gold"
    return "divergent"


def summarize_outcomes(outcomes: list[ReplayOutcome]) -> dict[str, Any]:
    scored = [o for o in outcomes if o.predicted is not None]
    regrets = [o.regret for o in outcomes if o.regret]
    return {
        "cases": len(outcomes),
        "parsed": len(scored),
        "parse_rate": len(scored) / len(outcomes) if outcomes else 0.0,
        "avg_rubric_score": sum(o.rubric_score for o in outcomes) / len(outcomes) if outcomes else 0.0,
        "decision_match_rate": sum(o.decision_match for o in outcomes) / len(outcomes) if outcomes else 0.0,
        "regret_counts": {label: regrets.count(label) for label in sorted(set(regrets))},
        "with_actual_decision": sum(1 for o in outcomes if o.actual_decision is not None),
    }


def outcome_from_prediction(
    case: ReplayCase,
    *,
    predicted: TriageOutput | None,
    raw: str,
) -> ReplayOutcome:
    if predicted is None:
        return ReplayOutcome(
            case_id=case.case_id,
            input=case.input,
            expected_decision=case.expected.decision,
            predicted=None,
            raw=raw,
            rubric_score=0.0,
            decision_match=False,
            actual_decision=case.actual_decision,
            regret=_regret_label(case.actual_decision, None, case.expected),
            notes=case.notes,
        )

    checks = rubric_reward_detail(case.expected, predicted, case.rubric)
    return ReplayOutcome(
        case_id=case.case_id,
        input=case.input,
        expected_decision=case.expected.decision,
        predicted=predicted,
        raw=raw,
        rubric_score=rubric_reward(case.expected, predicted, case.rubric),
        decision_match=predicted.decision == case.expected.decision,
        actual_decision=case.actual_decision,
        regret=_regret_label(case.actual_decision, predicted, case.expected),
        checks=checks,
        notes=case.notes,
    )


def write_replay_report(path: Path, outcomes: list[ReplayOutcome], summary: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "summary": summary,
        "outcomes": [
            {
                "case_id": o.case_id,
                "input": o.input,
                "predicted_decision": o.predicted.decision.value if o.predicted else None,
                "expected_decision": o.expected_decision.value,
                "rubric_score": o.rubric_score,
                "decision_match": o.decision_match,
                "actual_decision": o.actual_decision.value if o.actual_decision else None,
                "regret": o.regret,
                "notes": o.notes,
            }
            for o in outcomes
        ],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
