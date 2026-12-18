from property_assistant.schemas import Request, TicketDraft


def test_request_and_ticket_schema():
    assert Request(question="Where do I pay?").question == "Where do I pay?"
    assert TicketDraft(intent="rent_payment", urgency="low", summary="Pay rent").intent == "rent_payment"
