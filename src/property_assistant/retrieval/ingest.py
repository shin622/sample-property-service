"""Load approved PDF policies, chunk them, and write a local searchable index."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from pypdf import PdfReader

DEFAULT_SOURCE_DIR = Path("data/sample_policies")
DEFAULT_INDEX_PATH = Path("data/index/policy_index.json")


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _chunks(text: str, size: int = 1200, overlap: int = 180) -> Iterable[str]:
    """Split text into overlapping character windows without empty chunks."""
    if size <= overlap:
        raise ValueError("size must be greater than overlap")
    start = 0
    while start < len(text):
        chunk = text[start : start + size].strip()
        if chunk:
            yield chunk
        if start + size >= len(text):
            break
        start += size - overlap


def _read_pdf(path: Path) -> Iterable[Dict[str, object]]:
    reader = PdfReader(str(path))
    for page_number, page in enumerate(reader.pages, start=1):
        text = _clean_text(page.extract_text() or "")
        if text:
            yield {"text": text, "source": path.name, "page": page_number}


def build_index(
    source_dir: Path = DEFAULT_SOURCE_DIR,
    index_path: Path = DEFAULT_INDEX_PATH,
) -> int:
    """Extract all PDFs and persist citation-preserving chunks as JSON."""
    records: List[Dict[str, object]] = []
    for pdf_path in sorted(source_dir.glob("*.pdf")):
        for page_record in _read_pdf(pdf_path):
            for chunk_number, text in enumerate(_chunks(str(page_record["text"])), start=1):
                records.append(
                    {
                        "id": f"{page_record['source']}:{page_record['page']}:{chunk_number}",
                        "text": text,
                        "source": page_record["source"],
                        "page": page_record["page"],
                        "section": None,
                    }
                )

    if not records:
        raise FileNotFoundError(f"No PDF text found in {source_dir}")

    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(
        json.dumps({"version": 1, "documents": records}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    if os.getenv("RETRIEVAL_BACKEND", "local").lower() == "chroma":
        from .vectorstore import build_chroma_store

        build_chroma_store(records, os.getenv("CHROMA_PERSIST_DIR", "data/chroma"))
    return len(records)


def ingest_documents(path: Optional[str] = None) -> int:
    """Compatibility entry point used by scripts and the application."""
    source_dir = Path(path) if path else DEFAULT_SOURCE_DIR
    return build_index(source_dir=source_dir)


if __name__ == "__main__":
    count = ingest_documents()
    print(f"Indexed {count} chunks into {DEFAULT_INDEX_PATH}")
