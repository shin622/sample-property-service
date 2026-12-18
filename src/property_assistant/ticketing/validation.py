"""Deterministic validation rules for ticket drafts."""

from ..schemas import TicketDraft


def validate_ticket(ticket: TicketDraft) -> TicketDraft:
    """Validate a ticket draft using the schema and return it unchanged."""
    return TicketDraft.model_validate(ticket)
