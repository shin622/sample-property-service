# Evaluation

Đặt câu hỏi kiểm thử không chứa PII trong `questions.jsonl`.

Chạy baseline offline:

```bash
PYTHONPATH=src python3 evaluation/run_evaluation.py
```

Khi cài profile AI (`pip install -e '.[ai]'`), đặt `RAGAS_ENABLED=true` và `OPENAI_API_KEY` để runner gọi RAGAS cho faithfulness, answer relevancy và context precision. Nếu chưa có key, runner vẫn tạo deterministic baseline.
