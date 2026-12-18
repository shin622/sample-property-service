from property_assistant.ticketing.classify import classify
from property_assistant.ticketing.validation import validate_ticket


def test_ticket_draft_is_validated():
    ticket = validate_ticket(classify("I need help paying rent"))
    assert ticket.needs_human_review is True
