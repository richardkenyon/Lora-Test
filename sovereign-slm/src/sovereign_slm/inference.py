from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

from sovereign_slm.decision_support import conservative_fallback
from sovereign_slm.parsing import (
    extract_json,
    normalize_triage_payload,
    parse_triage_from_raw,
    payload_was_repaired,
)
from sovereign_slm.legal.rag import detect_ipp_hints, retrieve_for_scenario
from sovereign_slm.prompts import OUTPUT_JSON_SCHEMA_HINT, SYSTEM_PROMPT
from sovereign_slm.schemas import TriageOutput

logger = logging.getLogger(__name__)


@dataclass
class TriageResult:
    raw: str
    parsed: TriageOutput | None
    adjusted: TriageOutput | None = None
    citations: list[str] = field(default_factory=list)
    legal_context: str = ""
    ipp_hints: list[str] = field(default_factory=list)
    schema_repaired: bool = False


def build_system_prompt(*, legal_context: str | None = None) -> str:
    base = f"{SYSTEM_PROMPT}\n\nExpected JSON shape:\n{OUTPUT_JSON_SCHEMA_HINT}"
    if legal_context:
        base = f"{base}\n\n{legal_context}"
    return base


def build_chat_prompt(tokenizer, scenario: str, system: str | None = None) -> str:
    system = system or build_system_prompt()
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": scenario},
    ]
    if hasattr(tokenizer, "apply_chat_template"):
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    return f"System: {system}\nUser: {scenario}\nAssistant:"


def load_model(model: str, adapter_path: Path | None):
    from mlx_lm import load

    adapter = str(adapter_path) if adapter_path else None
    return load(model, adapter_path=adapter)


def generate_triage(
    model,
    tokenizer,
    scenario: str,
    *,
    max_tokens: int = 512,
    temperature: float = 0.0,
    use_rag: bool = False,
    repo_root: Path | None = None,
    rag_top_k: int = 5,
    apply_guards: bool = True,
) -> TriageResult:
    """Single runtime path: RAG → prompt → MLX → parse → optional confidence guard."""
    from mlx_lm import generate
    from mlx_lm.sample_utils import make_sampler

    root = repo_root or Path(__file__).resolve().parents[2]
    ipp_hints = detect_ipp_hints(scenario)
    citations: list[str] = []
    legal_context = ""

    if use_rag:
        chunks, legal_context = retrieve_for_scenario(
            scenario, repo_root=root, top_k=rag_top_k
        )
        citations = [c.citation for c in chunks]
        if not chunks:
            legal_context = (
                "No legal corpus loaded. Run: python scripts/fetch_legal_corpus.py"
            )

    system = build_system_prompt(legal_context=legal_context or None)
    prompt = build_chat_prompt(tokenizer, scenario, system=system)
    raw = generate(
        model,
        tokenizer,
        prompt=prompt,
        max_tokens=max_tokens,
        verbose=False,
        sampler=make_sampler(temperature),
    )

    parsed, normalized = parse_triage_from_raw(raw)
    schema_repaired = False
    if parsed is not None and normalized is not None:
        from sovereign_slm.parsing import extract_json

        payload = extract_json(raw)
        if payload is not None:
            schema_repaired = payload_was_repaired(payload, normalized)

    adjusted = None
    if parsed is not None and apply_guards:
        adjusted = conservative_fallback(parsed)

    return TriageResult(
        raw=raw,
        parsed=parsed,
        adjusted=adjusted,
        citations=citations,
        legal_context=legal_context,
        ipp_hints=ipp_hints,
        schema_repaired=schema_repaired,
    )
