"""Frontier config + client tests (no live API)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from sovereign_slm.frontier_config import FrontierSettings, bootstrap_frontier_env
from sovereign_slm.frontier_client import FrontierClient


def test_bootstrap_loads_sibling_cyber_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    cyber = tmp_path / "cyber-agent"
    cyber.mkdir()
    (cyber / ".env").write_text("LLM_PROVIDER=anthropic\nANTHROPIC_API_KEY=test-key\n", encoding="utf-8")
    sovereign = tmp_path / "sovereign-slm"
    sovereign.mkdir()
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    loaded = bootstrap_frontier_env(sovereign)
    assert str(cyber / ".env") in loaded
    settings = FrontierSettings.from_env(sovereign)
    assert settings.provider == "anthropic"
    assert settings.is_configured is True


def test_azure_openai_configured():
    settings = FrontierSettings(
        provider="azure_openai",
        model="gpt-4o",
        temperature=0.1,
        max_tokens=1024,
        openai_api_key="",
        anthropic_api_key="",
        azure_openai_endpoint="https://example.openai.azure.com",
        azure_openai_key="secret",
        azure_openai_deployment="gpt-4o",
        azure_openai_api_version="2024-12-01-preview",
        ollama_url="http://localhost:11434",
    )
    assert settings.is_configured is True


def test_openai_chat_parses_json():
    settings = FrontierSettings(
        provider="openai",
        model="gpt-4o",
        temperature=0.0,
        max_tokens=512,
        openai_api_key="sk-test",
        anthropic_api_key="",
        azure_openai_endpoint="",
        azure_openai_key="",
        azure_openai_deployment="",
        azure_openai_api_version="2024-12-01-preview",
        ollama_url="http://localhost:11434",
    )
    payload = {"choices": [{"message": {"content": '{"decision":"ask_clarifying_question"}'}}]}
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = payload

    with patch("sovereign_slm.frontier_client.httpx.Client.post", return_value=mock_response):
        with FrontierClient(settings) as client:
            text = client.chat("system", "user", json_mode=True)
    assert "ask_clarifying_question" in text
