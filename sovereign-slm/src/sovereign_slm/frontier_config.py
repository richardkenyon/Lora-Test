"""Frontier LLM config — same env vars as cyber-agent (shared .env)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def bootstrap_frontier_env(repo_root: Path | None = None) -> list[str]:
    """Load .env from sovereign-slm then cyber-agent sibling (first wins for each key)."""
    root = repo_root or Path(__file__).resolve().parents[2]
    loaded: list[str] = []
    cyber_env = root.parent / "cyber-agent" / ".env"
    sovereign_env = root / ".env"
    for path in (sovereign_env, cyber_env):
        if path.is_file():
            _load_dotenv(path)
            loaded.append(str(path))
    return loaded


@dataclass(frozen=True)
class FrontierSettings:
    provider: str
    model: str
    temperature: float
    max_tokens: int
    openai_api_key: str
    anthropic_api_key: str
    azure_openai_endpoint: str
    azure_openai_key: str
    azure_openai_deployment: str
    azure_openai_api_version: str
    ollama_url: str

    @classmethod
    def from_env(cls, repo_root: Path | None = None) -> FrontierSettings:
        bootstrap_frontier_env(repo_root)
        return cls(
            provider=os.getenv("LLM_PROVIDER", "azure_openai").lower(),
            model=os.getenv("LLM_MODEL", "gpt-4o"),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.1")),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS", "1024")),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
            azure_openai_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
            azure_openai_key=os.getenv("AZURE_OPENAI_KEY", ""),
            azure_openai_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", ""),
            azure_openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
            ollama_url=os.getenv("OLLAMA_URL", "http://localhost:11434"),
        )

    @property
    def is_configured(self) -> bool:
        if self.provider == "ollama":
            return True
        if self.provider == "openai":
            return bool(self.openai_api_key)
        if self.provider == "azure_openai":
            return bool(self.azure_openai_key and self.azure_openai_endpoint and self.azure_openai_deployment)
        if self.provider == "anthropic":
            return bool(self.anthropic_api_key)
        return False

    def status(self) -> dict[str, str | bool]:
        return {
            "provider": self.provider,
            "model": self.model,
            "configured": self.is_configured,
            "azure_deployment": self.azure_openai_deployment or "(unset)",
        }
