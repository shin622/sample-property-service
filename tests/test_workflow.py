from property_assistant.app import handle_question
from property_assistant.workflow import LANGGRAPH_ENABLED


def test_workflow_returns_response(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "false")
    result = handle_question("How do I pay rent?", "demo-session")
    assert result.answer
    assert result.ticket_draft is not None
    assert result.ticket_draft.intent == "rent_payment"


def test_langgraph_is_available_when_ai_profile_is_installed():
    assert LANGGRAPH_ENABLED is True
