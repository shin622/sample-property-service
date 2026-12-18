# Architecture

Luồng MVP: request → validation → retrieval → answer with citations → ticket draft → deterministic validation → response.

Hiện retrieval baseline đọc PDF trong `data/sample_policies/`, chia thành các chunk có overlap và lưu index JSON local tại `data/index/policy_index.json`. Search dùng lexical token overlap, giữ lại `source`, `page` và `score` để kiểm thử citation trước khi thay bằng embedding/vector database.

Khi `RETRIEVAL_BACKEND=chroma`, ingest dùng LangChain-Chroma với deterministic local embeddings và search dùng similarity search. LangGraph điều phối các node retrieve, answer, draft ticket và validation. LangSmith tracing và LangChain ChatOpenAI được bật qua biến môi trường; thiếu credentials thì local fallback vẫn hoạt động.

Chưa tích hợp ticketing thật, MCP, multi-agent hoặc SLA automation trong Week 1.
