"""Journey / conversation scenario shapes (Tacit decision + journey types)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from sovereign_slm.schemas import Rubric, TriageOutput


class ScenarioType(str, Enum):
    DECISION = "decision"
    JOURNEY = "journey"
    CONVERSATION = "conversation"


@dataclass
class ScenarioTurn:
    role: str
    content: str


@dataclass
class JourneyScenario:
    case_id: str
    scenario_type: ScenarioType
    turns: list[ScenarioTurn]
    expected: TriageOutput
    rubric: Rubric
    notes: str = ""


def load_journey_scenarios(path: Path) -> list[JourneyScenario]:
    scenarios: list[JourneyScenario] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        stype = ScenarioType(row.get("scenario_type", "journey"))
        turns_raw = row.get("turns") or []
        if not turns_raw and row.get("input"):
            turns_raw = [{"role": "scenario", "content": row["input"]}]
        turns = [ScenarioTurn(role=t["role"], content=t["content"]) for t in turns_raw]
        case_id = row.get("case_id") or row.get("id") or f"journey-{len(scenarios) + 1:03d}"
        scenarios.append(
            JourneyScenario(
                case_id=case_id,
                scenario_type=stype,
                turns=turns,
                expected=TriageOutput.model_validate(row["expected"]),
                rubric=Rubric.model_validate(row["rubric"]),
                notes=row.get("notes", ""),
            )
        )
    return scenarios


def flatten_journey_input(scenario: JourneyScenario) -> str:
    """Collapse multi-turn briefing into one triage prompt."""
    role_labels = {
        "briefing": "Briefing",
        "officer": "Officer notes",
        "scenario": "Scenario",
        "context": "Context",
        "user": "User",
        "system": "System",
    }
    parts: list[str] = []
    for turn in scenario.turns:
        label = role_labels.get(turn.role, turn.role.replace("_", " ").title())
        parts.append(f"## {label}\n{turn.content.strip()}")
    header = {
        ScenarioType.JOURNEY: "Privacy officer journey case — synthesise a triage from the thread below.",
        ScenarioType.CONVERSATION: "Multi-turn intake conversation — produce final triage JSON.",
        ScenarioType.DECISION: "Decision task.",
    }[scenario.scenario_type]
    return f"{header}\n\n" + "\n\n".join(parts)


def journey_to_replay_row(scenario: JourneyScenario) -> dict[str, Any]:
    return {
        "case_id": scenario.case_id,
        "scenario_type": scenario.scenario_type.value,
        "input": flatten_journey_input(scenario),
        "expected": scenario.expected.model_dump(),
        "rubric": scenario.rubric.model_dump(),
        "notes": scenario.notes,
    }
