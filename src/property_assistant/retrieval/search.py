"""Search the local policy index while preserving citation metadata."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Set

from ..schemas import Citation
from .ingest import DEFAULT_INDEX_PATH

_STOPWORDS: Set[str] = {
    "là", "và", "của", "cho", "các", "một", "những", "trong", "về",
    "the", "and", "for", "with", "what", "how", "are", "is", "to",
}
_MIN_SCORE = 0.3


def _tokens(value: str) -> Set[str]:
    words = re.findall(r"[\wÀ-ỹ]+", value.lower(), flags=re.UNICODE)
    return {word for word in words if len(word) > 1 and word not in _STOPWORDS}


def _load(index_path: Path) -> List[Dict[str, object]]:
    if not index_path.exists():
        return []
    payload = json.loads(index_path.read_text(encoding="utf-8"))
    return list(payload.get("documents", []))


def search(
    query: str,
    limit: int = 5,
    index_path: Optional[Path] = None,
) -> List[Citation]:
    """Return lexical matches from the local index, ordered by overlap score."""
    if not query.strip() or limit < 1:
        return []

    if os.getenv("RETRIEVAL_BACKEND", "local").lower() == "chroma":
        try:
            from .vectorstore import open_chroma_store

            results = open_chroma_store(os.getenv("CHROMA_PERSIST_DIR", "data/chroma")).similarity_search_with_relevance_scores(query, k=limit)
            return [
                Citation(
                    text=document.page_content,
                    source=str(document.metadata.get("source", "unknown")),
                    page=int(document.metadata["page"]) if document.metadata.get("page") is not None else None,
                    score=round(float(score), 4),
                )
                for document, score in results
                if float(score) > 0
            ]
        except (ImportError, ValueError, RuntimeError):
            # Keep the application usable if a persisted vector store is absent.
            pass

    query_tokens = _tokens(query)
    if not query_tokens:
        return []

    scored = []
    for record in _load(index_path or DEFAULT_INDEX_PATH):
        text = str(record.get("text", ""))
        overlap = query_tokens & _tokens(text)
        if overlap:
            score = len(overlap) / len(query_tokens)
            if score >= _MIN_SCORE:
                scored.append((score, len(overlap), record))

    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    citations: List[Citation] = []
    for score, _, record in scored[:limit]:
        citations.append(
            Citation(
                text=str(record["text"]),
                source=str(record["source"]),
                page=int(record["page"]) if record.get("page") is not None else None,
                section=str(record["section"]) if record.get("section") else None,
                score=round(score, 4),
            )
        )
    return citations
