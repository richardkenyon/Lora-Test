from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class LegalChunk(BaseModel):
    chunk_id: str
    source_type: Literal["legislation", "opc_ipp", "opc_guidance"]
    source_url: str
    title: str
    citation: str
    ipp_tags: list[str] = Field(default_factory=list)
    section_tags: list[str] = Field(default_factory=list)
    text: str
    fetched_at: str


def repo_legal_dir(repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[3]
    return root / "data" / "legal"


def corpus_path(repo_root: Path | None = None) -> Path:
    return repo_legal_dir(repo_root) / "corpus.jsonl"


def manifest_path(repo_root: Path | None = None) -> Path:
    return repo_legal_dir(repo_root) / "manifest.json"


def load_corpus(repo_root: Path | None = None) -> list[LegalChunk]:
    path = corpus_path(repo_root)
    if not path.exists():
        return []
    chunks: list[LegalChunk] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            chunks.append(LegalChunk.model_validate(json.loads(line)))
    return chunks


def save_corpus(chunks: list[LegalChunk], repo_root: Path | None = None) -> Path:
    out_dir = repo_legal_dir(repo_root)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = corpus_path(repo_root)
    with path.open("w", encoding="utf-8") as handle:
        for chunk in chunks:
            handle.write(chunk.model_dump_json())
            handle.write("\n")
    manifest = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "chunk_count": len(chunks),
        "sources": sorted({c.source_url for c in chunks}),
    }
    manifest_path(repo_root).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return path
