from pathlib import Path

from property_assistant.retrieval.ingest import build_index
from property_assistant.retrieval.search import search
from property_assistant.schemas import Request
from property_assistant.workflow import run_workflow


def test_missing_source_does_not_claim_verified_policy():
    result = run_workflow(Request(question="xyzzy-not-a-policy-term"))
    assert result.citations == []
    assert result.needs_human_review is True


def test_pdf_index_preserves_source_and_page(tmp_path: Path):
    source_dir = Path("data/sample_policies")
    index_path = tmp_path / "policy_index.json"
    count = build_index(source_dir, index_path)
    assert count > 0

    results = search("NỘI QUY CHUNG CƯ", index_path=index_path)
    assert results
    assert results[0].source == "SRC_policy.pdf"
    assert results[0].page is not None
