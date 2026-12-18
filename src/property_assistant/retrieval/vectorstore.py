"""LangChain-Chroma vector store adapter for the policy chunks."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, List


class HashEmbeddings:
    """Deterministic local embeddings for a no-API-key Chroma smoke test."""

    def _embed(self, text: str) -> list[float]:
        vector = [0.0] * 64
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "big") % len(vector)
            vector[index] += 1.0
        norm = sum(value * value for value in vector) ** 0.5 or 1.0
        return [value / norm for value in vector]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


def build_chroma_store(records: List[dict[str, Any]], persist_directory: str):
    from langchain_chroma import Chroma
    from langchain_core.documents import Document

    documents = [
        Document(
            page_content=str(record["text"]),
            metadata={"source": record["source"], "page": record["page"]},
        )
        for record in records
    ]
    return Chroma.from_documents(
        documents=documents,
        embedding=HashEmbeddings(),
        persist_directory=str(Path(persist_directory)),
        collection_name="property_policies",
    )


def open_chroma_store(persist_directory: str):
    from langchain_chroma import Chroma

    return Chroma(
        collection_name="property_policies",
        embedding_function=HashEmbeddings(),
        persist_directory=str(Path(persist_directory)),
    )
