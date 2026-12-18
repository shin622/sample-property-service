"""LangGraph RAG workflow with an offline-compatible fallback."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict
import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from .observability.tracing import trace_run
from .retrieval.search import search
from .schemas import Citation, Request, Response, TicketDraft
from .ticketing.classify import classify
from .ticketing.validation import validate_ticket


class WorkflowState(TypedDict, total=False):
    request: Request
    citations: List[Citation]
    answer: str
    ticket_draft: Optional[TicketDraft]
    needs_human_review: bool


def retrieve_node(state: WorkflowState) -> Dict[str, Any]:
    return {"citations": search(state["request"].question, limit=3)}


def answer_node(state: WorkflowState) -> Dict[str, Any]:
    citations = state.get("citations", [])
    if not citations:
        return {
            "answer": "Không tìm thấy đoạn chính sách phù hợp để xác minh câu trả lời.",
            "needs_human_review": True,
        }
    excerpts = "\n\n".join(
        f"[{citation.source}, trang {citation.page}] {citation.text}"
        for citation in citations
    )
    if os.getenv("OPENAI_API_KEY") and os.getenv("LLM_ENABLED", "false").lower() == "true":
        try:
            from langchain_openai import ChatOpenAI

            prompt = (
                "Bạn là trợ lý chính sách thuê nhà. Trả lời bằng tiếng Việt, chỉ dùng context "
                "bên dưới, không bịa chính sách. Nếu context chưa đủ, nói rõ cần nhân viên kiểm tra.\n\n"
                f"Question: {state['request'].question}\nContext:\n{excerpts}"
            )
            base_url = os.getenv("OPENAI_BASE_URL") or None
            answer = ChatOpenAI(
                model=os.getenv("MODEL_NAME", "gpt-4o-mini"),
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=base_url,
                temperature=0,
            ).invoke(prompt)
            return {"answer": str(answer.content), "needs_human_review": True}
        except Exception:
            pass
    return {
        "answer": f"Các đoạn chính sách liên quan được tìm thấy:\n\n{excerpts}",
        "needs_human_review": True,
    }


def ticket_node(state: WorkflowState) -> Dict[str, Any]:
    request = state["request"]
    return {"ticket_draft": classify(request.question, state.get("citations", []))}


def validation_node(state: WorkflowState) -> Dict[str, Any]:
    ticket = state.get("ticket_draft")
    return {"ticket_draft": validate_ticket(ticket) if ticket else None}


def _build_langgraph():
    """Build the real LangGraph when the optional AI profile is installed."""
    from langgraph.graph import END, START, StateGraph

    graph = StateGraph(WorkflowState)
    graph.add_node("retrieve_policy", retrieve_node)
    graph.add_node("generate_answer", answer_node)
    graph.add_node("draft_ticket", ticket_node)
    graph.add_node("validate_output", validation_node)
    graph.add_edge(START, "retrieve_policy")
    graph.add_edge("retrieve_policy", "generate_answer")
    graph.add_edge("generate_answer", "draft_ticket")
    graph.add_edge("draft_ticket", "validate_output")
    graph.add_edge("validate_output", END)
    return graph.compile()


try:
    workflow_graph = _build_langgraph()
    LANGGRAPH_ENABLED = True
except ImportError:
    workflow_graph = None
    LANGGRAPH_ENABLED = False


def _fallback_invoke(state: WorkflowState) -> WorkflowState:
    for node in (retrieve_node, answer_node, ticket_node, validation_node):
        state.update(node(state))
    return state


def run_workflow(request: Request) -> Response:
    """Run retrieval, grounded answer, ticket classification and validation."""
    initial: WorkflowState = {"request": request}
    with trace_run("tenant_support_workflow", session_id=request.session_id):
        state = workflow_graph.invoke(initial) if workflow_graph else _fallback_invoke(initial)
    return Response(
        answer=state["answer"],
        citations=state.get("citations", []),
        ticket_draft=state.get("ticket_draft"),
        needs_human_review=state.get("needs_human_review", True),
    )
