"""Frontier teacher RLVR tests (mocked API)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from sovereign_slm.frontier_config import FrontierSettings
from sovereign_slm.frontier_rlvr import collect_frontier_teacher, summarize_frontier_collection
from sovereign_slm.schemas import Decision, RiskLevel, Rubric, TriageOutput
from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway


def _gold_row(scenario: str) -> dict:
    expected = TriageOutput(
        decision=Decision.ASK,
        risk_level=RiskLevel.MEDIUM,
        primary_ipp="IPP 11",
        relevant_ipps=["IPP 11"],
        legislative_pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
        lawful_basis=LawfulBasis.UNCLEAR,
        reasoning_summary="Test reasoning.",
        recommended_next_step="Ask clarifying questions.",
        confidence=0.8,
        ipp12_gateway=IPP12Gateway.NOT_APPLICABLE,
    )
    return {
        "input": scenario,
        "expected": expected.model_dump(),
        "rubric": Rubric(primary_ipp="IPP 11", must_ask_before_decide=True).model_dump(),
    }


@pytest.fixture
def rubrics_file(tmp_path: Path) -> Path:
    path = tmp_path / "rubrics.jsonl"
    path.write_text(json.dumps(_gold_row("Council proposes sharing ratepayer emails.")) + "\n", encoding="utf-8")
    return path


@pytest.fixture
def azure_settings() -> FrontierSettings:
    return FrontierSettings(
        provider="azure_openai",
        model="gpt-test",
        temperature=0.1,
        max_tokens=512,
        openai_api_key="",
        anthropic_api_key="",
        azure_openai_endpoint="https://example.openai.azure.com",
        azure_openai_key="secret",
        azure_openai_deployment="gpt-test",
        azure_openai_api_version="2024-12-01-preview",
        ollama_url="http://localhost:11434",
    )


def test_summarize_frontier_collection():
    from sovereign_slm.frontier_rlvr import FrontierCollectResult

    expected = TriageOutput.model_validate(_gold_row("x")["expected"])
    rubric = Rubric.model_validate(_gold_row("x")["rubric"])
    rows = [
        FrontierCollectResult("x", expected, rubric, expected, "{}", 0.9, "frontier", 100.0),
        FrontierCollectResult("y", expected, rubric, expected, "{}", 1.0, "gold_fallback", 50.0),
    ]
    summary = summarize_frontier_collection(rows)
    assert summary["total_rows"] == 2
    assert summary["frontier_winners"] == 1


def test_collect_frontier_teacher_mock(rubrics_file: Path, tmp_path: Path, azure_settings: FrontierSettings):
    good_json = json.dumps(_gold_row("Council proposes sharing ratepayer emails.")["expected"])
    parsed = TriageOutput.model_validate(_gold_row("x")["expected"])

    def fake_gen(client, scenario, **kwargs):  # noqa: ANN001
        return {
            "raw": good_json,
            "parsed": parsed,
            "adjusted": None,
            "latency_ms": 120.0,
        }

    collected = collect_frontier_teacher(
        tmp_path,
        rubrics_file,
        settings=azure_settings,
        min_reward=0.5,
        generate_fn=fake_gen,
    )
    assert len(collected) >= 1
    assert collected[0].source == "frontier"
