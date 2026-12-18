"""Shared request, retrieval, ticket and response contracts."""

from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

Urgency = Literal["low", "medium", "high", "critical"]
Intent = Literal["rent_payment", "lease_policy", "maintenance", "general_inquiry", "unknown"]


class Request(BaseModel):
    question: str = Field(min_length=1)
    session_id: Optional[str] = None


class Citation(BaseModel):
    text: str
    source: str
    page: Optional[int] = None
    section: Optional[str] = None
    score: Optional[float] = None


class TicketDraft(BaseModel):
    intent: Intent
    urgency: Urgency
    summary: str
    citations: List[Citation] = []
    needs_human_review: bool = False


class Response(BaseModel):
    answer: str
    citations: List[Citation] = []
    ticket_draft: Optional[TicketDraft] = None
    needs_human_review: bool = False
