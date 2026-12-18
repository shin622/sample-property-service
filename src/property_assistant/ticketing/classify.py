"""Create ticket drafts without sending tickets to a real system."""

from __future__ import annotations

from ..schemas import Citation, TicketDraft


def classify(question: str, citations: list[Citation] | None = None) -> TicketDraft:
    lowered = question.lower()
    if any(word in lowered for word in ("khẩn cấp", "cháy", "rò rỉ", "nguy hiểm", "emergency")):
        intent, urgency = "maintenance", "critical"
    elif any(word in lowered for word in ("sửa", "hỏng", "bảo trì", "maintenance", "leak")):
        intent, urgency = "maintenance", "high"
    elif any(word in lowered for word in ("phí", "thanh toán", "tiền", "rent", "payment")):
        intent, urgency = "rent_payment", "medium"
    elif any(word in lowered for word in ("nội quy", "quy định", "policy", "lease")):
        intent, urgency = "lease_policy", "low"
    else:
        intent, urgency = "general_inquiry", "low"
    return TicketDraft(
        intent=intent,
        urgency=urgency,
        summary=question,
        citations=citations or [],
        needs_human_review=True,
    )
