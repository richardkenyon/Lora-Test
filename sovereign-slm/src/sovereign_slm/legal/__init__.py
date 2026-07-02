"""NZ Privacy Act legal corpus — primary sources for RAG grounding."""

from sovereign_slm.legal.corpus import LegalChunk, corpus_path, load_corpus
from sovereign_slm.legal.rag import LegalRetriever, format_retrieved_context, retrieve_for_scenario

__all__ = [
    "LegalChunk",
    "LegalRetriever",
    "corpus_path",
    "format_retrieved_context",
    "load_corpus",
    "retrieve_for_scenario",
]
