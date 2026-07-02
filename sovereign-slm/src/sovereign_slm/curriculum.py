"""OOD-driven adaptive curriculum — weights novel officer feedback in the flywheel."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sovereign_slm.feedback import FeedbackEvent, FeedbackLabel, load_events
from sovereign_slm.schemas import Rubric, TriageOutput


@dataclass
class CurriculumPlan:
    ood_pending: int = 0
    ood_repeats: int = 3
    rlvr_draws_boost: int = 0
    ood_rubric_rows: list[dict[str, Any]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def ood_rubrics_path(repo_root: Path) -> Path:
    return repo_root / "data" / "feedback" / "ood_rubrics.jsonl"


def plan_curriculum(repo_root: Path, cfg: dict[str, Any] | None = None) -> CurriculumPlan:
    """Inspect pending OOD officer events and plan training emphasis."""
    curriculum_cfg = (cfg or {}).get("curriculum") or {}
    ood_repeats = int(curriculum_cfg.get("ood_repeats", 3))
    draws_per_ood = int(curriculum_cfg.get("rlvr_draws_per_ood", 2))

    ood_events = [
        e
        for e in load_events(repo_root, ingested=False)
        if e.label == FeedbackLabel.OOD
    ]

    plan = CurriculumPlan(
        ood_pending=len(ood_events),
        ood_repeats=ood_repeats,
        rlvr_draws_boost=len(ood_events) * draws_per_ood,
    )

    for event in ood_events:
        target = event.corrected_output or event.model_output
        if target is None:
            plan.notes.append(f"OOD {event.event_id[:8]} skipped — no gold output for rubric")
            continue
        rubric = event.rubric or Rubric(
            primary_ipp=target.primary_ipp,
            required_pathway=target.legislative_pathway,
            required_ipps=target.relevant_ipps,
        )
        plan.ood_rubric_rows.append(
            {
                "case_id": f"ood-{event.event_id[:8]}",
                "input": event.scenario,
                "expected": target.model_dump(),
                "rubric": rubric.model_dump(),
                "source_event_id": event.event_id,
            }
        )

    if plan.ood_pending:
        plan.notes.append(
            f"{plan.ood_pending} OOD event(s) → repeat ×{ood_repeats} in queue, "
            f"RLVR +{plan.rlvr_draws_boost} draws"
        )
    return plan


def write_ood_rubrics(repo_root: Path, rows: list[dict[str, Any]]) -> Path | None:
    if not rows:
        return None
    path = ood_rubrics_path(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row))
            handle.write("\n")
    return path


def apply_curriculum(repo_root: Path, cfg: dict[str, Any] | None = None) -> CurriculumPlan:
    """Write OOD rubrics file for RLVR and return plan (ingest applies repeats)."""
    plan = plan_curriculum(repo_root, cfg)
    write_ood_rubrics(repo_root, plan.ood_rubric_rows)
    return plan
