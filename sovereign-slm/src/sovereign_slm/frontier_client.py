"""Sync frontier LLM client — mirrors cyber-agent LLMClient env contract."""

from __future__ import annotations

import json
from typing import Any

import httpx

from sovereign_slm.frontier_config import FrontierSettings


class FrontierClientError(Exception):
    pass


class FrontierClient:
    """OpenAI-compatible chat calls (same providers as cyber-agent)."""

    def __init__(self, settings: FrontierSettings | None = None, *, timeout: float = 300.0) -> None:
        self.settings = settings or FrontierSettings.from_env()
        self._client = httpx.Client(timeout=timeout)

    @property
    def is_configured(self) -> bool:
        return self.settings.is_configured

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> FrontierClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        json_mode: bool = True,
        model: str | None = None,
    ) -> str:
        if not self.is_configured:
            raise FrontierClientError(
                "Frontier LLM not configured. Reuse cyber-agent .env: "
                "LLM_PROVIDER, AZURE_OPENAI_* or ANTHROPIC_API_KEY / OPENAI_API_KEY"
            )

        provider = self.settings.provider
        if provider == "ollama":
            return self._call_ollama(system_prompt, user_prompt, json_mode=json_mode, model=model)
        if provider == "openai":
            return self._call_openai(system_prompt, user_prompt, json_mode=json_mode, model=model)
        if provider == "azure_openai":
            return self._call_azure_openai(system_prompt, user_prompt, json_mode=json_mode, model=model)
        if provider == "anthropic":
            return self._call_anthropic(system_prompt, user_prompt, json_mode=json_mode, model=model)
        raise FrontierClientError(f"Unknown LLM_PROVIDER: {provider}")

    def _call_ollama(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        json_mode: bool,
        model: str | None,
    ) -> str:
        payload: dict[str, Any] = {
            "model": model or self.settings.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "options": {
                "temperature": self.settings.temperature,
                "num_predict": self.settings.max_tokens,
            },
        }
        if json_mode:
            payload["format"] = "json"
        response = self._client.post(
            f"{self.settings.ollama_url.rstrip('/')}/api/chat",
            json=payload,
        )
        if response.status_code != 200:
            raise FrontierClientError(f"Ollama error {response.status_code}: {response.text[:300]}")
        content = response.json().get("message", {}).get("content", "")
        if not content:
            raise FrontierClientError("Ollama returned empty response")
        return content

    def _call_openai(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        json_mode: bool,
        model: str | None,
    ) -> str:
        payload: dict[str, Any] = {
            "model": model or self.settings.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.settings.temperature,
            "max_tokens": self.settings.max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        response = self._client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        if response.status_code != 200:
            raise FrontierClientError(f"OpenAI error {response.status_code}: {response.text[:300]}")
        return response.json()["choices"][0]["message"]["content"]

    def _call_azure_openai(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        json_mode: bool,
        model: str | None,
    ) -> str:
        endpoint = self.settings.azure_openai_endpoint.rstrip("/")
        deployment = model or self.settings.azure_openai_deployment
        url = (
            f"{endpoint}/openai/deployments/{deployment}/chat/completions"
            f"?api-version={self.settings.azure_openai_api_version}"
        )
        user_content = user_prompt
        if json_mode and "json" not in (system_prompt + user_prompt).lower():
            user_content = user_prompt + "\n\nRespond with valid JSON only."
        payload: dict[str, Any] = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            "temperature": self.settings.temperature,
            "max_completion_tokens": self.settings.max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        response = self._client.post(
            url,
            headers={
                "api-key": self.settings.azure_openai_key,
                "Content-Type": "application/json",
            },
            json=payload,
        )
        if response.status_code != 200:
            raise FrontierClientError(f"Azure OpenAI error {response.status_code}: {response.text[:300]}")
        return response.json()["choices"][0]["message"]["content"]

    def _call_anthropic(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        json_mode: bool,
        model: str | None,
    ) -> str:
        user_content = user_prompt
        if json_mode:
            user_content = user_prompt + "\n\nRespond with valid JSON only."
        response = self._client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": self.settings.anthropic_api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            json={
                "model": model or self.settings.model,
                "max_tokens": self.settings.max_tokens,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_content}],
            },
        )
        if response.status_code != 200:
            raise FrontierClientError(f"Anthropic error {response.status_code}: {response.text[:300]}")
        return response.json()["content"][0]["text"]
