# Property Services Assistant

MVP Week 1 cho Tenant Support & SLA Assurance: trả lời câu hỏi về chính sách thuê nhà/thanh toán bằng RAG, dẫn nguồn và tạo ticket nháp.

## Trạng thái

Đây là skeleton project. Các module và hợp đồng dữ liệu đã được tạo để nhóm triển khai song song.

## Bắt đầu

```bash
cp .env.example .env
pip install -e ".[dev]"
PYTHONPATH=src python3 -m property_assistant.retrieval.ingest
pytest
PYTHONPATH=src python3 -m property_assistant.app
PYTHONPATH=src python3 -m property_assistant.server
```

Không đưa API key, PII, hợp đồng thật hoặc index sinh tự động vào repository.

## Nạp chính sách

Đặt PDF được phép chia sẻ vào `data/sample_policies/`, sau đó chạy lệnh ingest. Index local sẽ được tạo tại `data/index/policy_index.json` và bị loại khỏi Git. Khi tài liệu thay đổi, chạy lại ingest để tạo index mới.

MVP có local lexical retrieval làm fallback. Có thể bật LangChain-Chroma VectorDB local bằng:

```bash
pip install -e '.[ai]'
RETRIEVAL_BACKEND=chroma PYTHONPATH=src python3 -m property_assistant.retrieval.ingest
```

LangGraph được dùng để điều phối các node retrieve → answer → ticket → validate. Đặt `LLM_ENABLED=true` cùng `OPENAI_API_KEY` để node answer dùng LangChain `ChatOpenAI`; nếu không, hệ thống dùng extractive fallback.

Với API gateway OpenAI-compatible, đặt thêm `OPENAI_BASE_URL` và tên model trong `.env`. Ví dụ:

```env
OPENAI_BASE_URL=https://aiportalapi.stu-platform.live/jpe
MODEL_NAME=GPT-4o-mini
OPENAI_API_KEY=your-key
```

Để bật LangSmith tracing:

```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY=your-key
export LANGCHAIN_PROJECT=property-services-assistant
```

Để chạy RAGAS model-based evaluation, đặt thêm `RAGAS_ENABLED=true` và `OPENAI_API_KEY` rồi chạy evaluation runner.

## HTTP server

Khởi động server liên tục với giao diện chat:

```bash
PYTHONPATH=src python3 -m property_assistant.server --host 127.0.0.1 --port 8000
```

Kiểm tra:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"NỘI QUY CHUNG CƯ","session_id":"demo-1"}'
```

Nhấn `Ctrl+C` để dừng server.

Mở `http://127.0.0.1:8000/` trên trình duyệt để sử dụng giao diện hỏi đáp liên tục. Nhấn Enter để gửi câu hỏi; dùng Shift+Enter để xuống dòng.
