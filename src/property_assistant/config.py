"""Environment-based application configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    model_provider: str | None = os.getenv("MODEL_PROVIDER")
    model_name: str | None = os.getenv("MODEL_NAME")
    vector_db_url: str | None = os.getenv("VECTOR_DB_URL")
    retrieval_backend: str = os.getenv("RETRIEVAL_BACKEND", "local")
    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", "data/chroma")
    langsmith_project: str = os.getenv("LANGCHAIN_PROJECT", "property-services-assistant")
    tracing_enabled: bool = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"


def get_settings() -> Settings:
    return Settings()
