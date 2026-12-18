"""Application entry point for the Week 1 demo."""

from __future__ import annotations

from .schemas import Request, Response
from .workflow import run_workflow


def handle_question(question: str, session_id: str | None = None) -> Response:
    """Handle one tenant question through the application workflow."""
    return run_workflow(Request(question=question, session_id=session_id))


if __name__ == "__main__":
    print(handle_question("How can I pay my rent?"))
