"""LangSmith tracing with a privacy-conscious local fallback."""

from __future__ import annotations

import logging
import os
from contextlib import contextmanager
from typing import Iterator, Optional

logger = logging.getLogger("property_assistant")

try:
    from dotenv import load_dotenv

    load_dotenv()
    if os.getenv("LANGCHAIN_API_KEY") and not os.getenv("LANGSMITH_API_KEY"):
        os.environ["LANGSMITH_API_KEY"] = os.environ["LANGCHAIN_API_KEY"]
except ImportError:
    pass


@contextmanager
def trace_run(name: str, session_id: Optional[str] = None) -> Iterator[None]:
    """Use LangSmith when configured; otherwise record safe local metadata."""
    try:
        from langsmith import trace

        metadata = {"session_id_present": bool(session_id)}
        with trace(name=name, run_type="chain", metadata=metadata):
            yield
    except ImportError:
        logger.info("run=%s session_id_present=%s", name, bool(session_id))
        yield
