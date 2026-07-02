from __future__ import annotations

import re
from pathlib import Path

from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from sovereign_slm.legal.corpus import LegalChunk, load_corpus, repo_legal_dir

# Scenario keyword → likely IPPs (boost retrieval)
IPP_HINTS: dict[str, list[str]] = {
    r"\boverseas\b|\babroad\b|\bforeign\b|\boffshore\b|\bcloud\b|\bus\b|\bvendor in (?:the )?states\b": [
        "IPP 12",
        "IPP 11",
    ],
    r"\baccess request\b|\bipp 6\b|\bright of access\b|\brequest (?:all )?personal information\b": ["IPP 6"],
    r"\bcorrect(?:ion)?\b|\bipp 7\b|\bamend (?:my )?record\b": ["IPP 7"],
    r"\bretention\b|\bdelete\b|\bipp 9\b|\bkeep(?:ing)? (?:data )?too long\b": ["IPP 9"],
    r"\bsecurity\b|\bbreach\b|\bencrypt\b|\bipp 5\b": ["IPP 5"],
    r"\baccuracy\b|\boutdated\b|\bipp 8\b": ["IPP 8"],
    r"\bsecondary use\b|\bcredit scor\b|\bmarketing\b|\breuse\b|\bipp 10\b|\boriginal purpose\b": [
        "IPP 1",
        "IPP 10",
    ],
    r"\bdisclos\b|\bshare with\b|\bthird party\b|\bipp 11\b": ["IPP 11", "IPP 12"],
    r"\bcollect(?:ion)?\b|\bnotice\b|\bipp 1\b|\bipp 3\b|\bipp 3a\b": ["IPP 1", "IPP 3", "IPP 3A"],
    r"\bhealth\b|\bhipc\b|\bdhb\b|\bpatient\b|\bmedical\b|\bclinical\b": ["HIPC", "IPP 11", "IPP 12"],
    r"\bagent\b|\bprocessor\b|\bcloud service\b|\bs 11\b|\bsection 11\b": ["IPP 12"],
    r"\bunique identifier\b|\bipp 13\b|\bnhi\b|\bnational id\b": ["IPP 13"],
}


def detect_ipp_hints(scenario: str) -> list[str]:
    text = scenario.lower()
    found: list[str] = []
    for pattern, ipps in IPP_HINTS.items():
        if re.search(pattern, text, re.I):
            found.extend(ipps)
    # preserve order, unique
    seen: set[str] = set()
    ordered: list[str] = []
    for ipp in found:
        if ipp not in seen:
            seen.add(ipp)
            ordered.append(ipp)
    return ordered


def format_retrieved_context(chunks: list[LegalChunk]) -> str:
    if not chunks:
        return ""
    parts = [
        "Authoritative sources retrieved for this scenario (cite these; do not invent statutory text):",
    ]
    for i, chunk in enumerate(chunks, start=1):
        parts.append(f"\n--- Source {i}: {chunk.citation} ---")
        parts.append(f"URL: {chunk.source_url}")
        parts.append(chunk.text[:3500])
    parts.append(
        "\nUse the sources above for IPP/pathway analysis. If sources are silent, say what is missing."
    )
    return "\n".join(parts)


class LegalRetriever:
    def __init__(self, chunks: list[LegalChunk] | None = None, repo_root: Path | None = None):
        self.repo_root = repo_root
        self.chunks = chunks if chunks is not None else load_corpus(repo_root)
        self._vectorizer: TfidfVectorizer | None = None
        self._matrix = None
        if self.chunks:
            self._build_index()

    @property
    def ready(self) -> bool:
        return bool(self.chunks)

    def _build_index(self) -> None:
        docs = [
            f"{c.title}\n{c.citation}\n{' '.join(c.ipp_tags)}\n{c.text}" for c in self.chunks
        ]
        self._vectorizer = TfidfVectorizer(stop_words="english", max_features=50000)
        self._matrix = self._vectorizer.fit_transform(docs)

    def retrieve(self, scenario: str, *, top_k: int = 5) -> list[LegalChunk]:
        if not self.chunks or self._vectorizer is None or self._matrix is None:
            return []

        hints = detect_ipp_hints(scenario)
        query = scenario + " " + " ".join(hints)
        query_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self._matrix).flatten()

        # Boost chunks whose ipp_tags match detected hints
        for i, chunk in enumerate(self.chunks):
            overlap = set(chunk.ipp_tags) & set(hints)
            if overlap:
                scores[i] += 0.35 * len(overlap)
            if "HIPC" in hints and "health" in chunk.text.lower():
                scores[i] += 0.2
            if hints and any(h in chunk.ipp_tags for h in hints):
                scores[i] += 0.15

        ranked = sorted(range(len(self.chunks)), key=lambda i: scores[i], reverse=True)
        selected: list[LegalChunk] = []
        seen_ids: set[str] = set()
        for idx in ranked:
            chunk = self.chunks[idx]
            if chunk.chunk_id in seen_ids:
                continue
            if scores[idx] <= 0 and selected:
                break
            selected.append(chunk)
            seen_ids.add(chunk.chunk_id)
            if len(selected) >= top_k:
                break

        # Ensure s11 guidance included for overseas/agent scenarios
        if any(re.search(p, scenario, re.I) for p in [r"overseas", r"agent", r"cloud", r"foreign"]):
            for chunk in self.chunks:
                if chunk.chunk_id == "legislation-s11" and chunk.chunk_id not in seen_ids:
                    selected.insert(0, chunk)
                    seen_ids.add(chunk.chunk_id)
                    break
        return selected[:top_k]


@lru_cache(maxsize=4)
def _cached_retriever(repo_root_key: str) -> LegalRetriever:
    root = Path(repo_root_key) if repo_root_key else None
    return LegalRetriever(repo_root=root)


def retrieve_for_scenario(
    scenario: str,
    *,
    repo_root: Path | None = None,
    top_k: int = 5,
) -> tuple[list[LegalChunk], str]:
    key = str((repo_root or Path(__file__).resolve().parents[3]).resolve())
    retriever = _cached_retriever(key)
    if not retriever.ready:
        return [], ""
    chunks = retriever.retrieve(scenario, top_k=top_k)
    return chunks, format_retrieved_context(chunks)


def ensure_corpus_exists(repo_root: Path | None = None) -> Path:
    path = repo_legal_dir(repo_root) / "corpus.jsonl"
    if path.exists():
        return path
    raise FileNotFoundError(
        f"Legal corpus not found at {path}. Run: python scripts/fetch_legal_corpus.py"
    )
