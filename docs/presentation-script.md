# Kịch bản thuyết trình: Property Services Assistant

> Thời lượng gợi ý: 10–12 phút trình bày + 3–5 phút demo và hỏi đáp.
> Ảnh `tieu_chi.jpg` là tiêu chí chấm C1–C6; không phải yêu cầu bổ sung về chủ đề.

## 1. Mục tiêu bài trình bày

Đề tài: **Property Services Assistant – trợ lý hỗ trợ cư dân/người thuê và đảm bảo SLA**.

Thông điệp chính:

> Hệ thống giúp người thuê tra cứu chính sách có dẫn nguồn, đồng thời chuẩn hóa yêu cầu thành ticket nháp để nhân viên xử lý nhanh hơn. Đây là công cụ hỗ trợ quyết định, không tự thay thế nhân viên và không tự gửi ticket thật.

## 2. Nội dung theo slide và lời thoại

### Slide 1 — Tên đề tài và bài toán

**Trên slide**

- Property Services Assistant
- Tenant Support & SLA Assurance
- RAG policy assistant + ticket draft
- Nhóm / thành viên / thời gian

**Lời thoại**

“Trong môi trường quản lý bất động sản, cư dân thường hỏi các vấn đề như nội quy, thanh toán hoặc sự cố bảo trì. Nếu nhân viên trả lời thủ công, thời gian phản hồi không ổn định và dễ trả lời thiếu căn cứ. Nhóm xây dựng một MVP để tra cứu chính sách có citation và tạo ticket nháp có phân loại mức độ ưu tiên.”

### Slide 2 — Nhu cầu nghiệp vụ và phạm vi

**Trên slide**

**Nhu cầu:** trả lời nhanh, có căn cứ, chuyển tiếp rõ ràng cho nhân viên.

**Trong phạm vi MVP:**

- Nhận câu hỏi tiếng Việt/tiếng Anh ở dạng text.
- Tìm các đoạn liên quan trong PDF chính sách được duyệt.
- Trả lời dựa trên context và giữ source/page.
- Phân loại intent và urgency.
- Tạo ticket nháp, validate schema, đánh dấu cần người kiểm tra.

**Ngoài phạm vi:**

- Chưa gửi ticket tới hệ thống bên ngoài.
- Chưa xử lý thanh toán thật, dữ liệu cá nhân hoặc hợp đồng thật.
- Chưa cam kết SLA tự động.

**Lời thoại**

“Nhóm cố ý giới hạn phạm vi để chứng minh được luồng cốt lõi và an toàn. Hệ thống chỉ dùng tài liệu được phép chia sẻ; nếu không tìm thấy context, hệ thống không khẳng định chính sách mà chuyển trạng thái cần human review.”

### Slide 3 — Người dùng và tiêu chí thành công

**Trên slide**

- Người thuê/cư dân: hỏi và nhận câu trả lời có nguồn.
- Nhân viên vận hành: nhận ticket nháp đã phân loại.
- Quản lý: theo dõi khả năng mở rộng sang SLA thật.

**Tiêu chí thành công của MVP:**

1. PDF được ingest thành các chunk có source và page.
2. Câu hỏi có context trả về citation.
3. Câu hỏi thiếu context không bị trả lời như đã xác minh.
4. Ticket có intent, urgency, summary và trạng thái human review.
5. Luồng chạy được qua API/UI và có test tự động.

### Slide 4 — Kiến trúc tổng thể

**Trên slide**

```text
User/UI/API
    |
validation (Request)
    |
retrieve_policy -> generate_answer -> draft_ticket -> validate_output
    |                    |                 |
local lexical index   grounded answer   TicketDraft
or Chroma             + citations       + human review
```

**Lời thoại**

“Luồng xử lý được tách thành các node có trách nhiệm rõ ràng. Request được kiểm tra trước; retrieval lấy tối đa ba citation; answer chỉ dùng context; ticketing phân loại câu hỏi; validation kiểm tra lại hợp đồng dữ liệu. Nếu có LangGraph thì graph được compile, nếu không có profile AI thì có fallback tuần tự để MVP vẫn chạy offline.”

### Slide 5 — Pipeline dữ liệu và RAG

**Trên slide**

1. Đọc PDF trong `data/sample_policies/`.
2. Làm sạch text theo trang.
3. Chia chunk 1.200 ký tự, overlap 180 ký tự.
4. Lưu JSON index với `id`, `text`, `source`, `page`.
5. Search lexical theo token overlap; tùy chọn Chroma similarity search.
6. Đưa citation vào answer và ticket draft.

**Bằng chứng demo/kỹ thuật**

- Tài liệu mẫu: `SRC_policy.pdf`, 52 trang.
- Kết quả ingest hiện tại: 145 chunks.
- Citation giữ được tên file và số trang.

**Lời thoại**

“Điểm quan trọng không chỉ là tìm được text, mà là giữ metadata để người dùng và nhân viên có thể kiểm tra lại nguồn. Local lexical retrieval là baseline dễ kiểm thử; Chroma là hướng mở rộng khi cần semantic search.”

### Slide 6 — Answer grounding và an toàn

**Trên slide**

- Có citation: trả về các đoạn chính sách liên quan.
- Không có citation: thông báo chưa tìm thấy căn cứ và bật `needs_human_review`.
- Nếu bật LLM: prompt yêu cầu chỉ dùng context, không bịa chính sách.
- Ticket luôn là draft và luôn cần human review trong MVP.

**Lời thoại**

“Đây là cơ chế giảm hallucination ở mức thiết kế. LLM không được xem là nguồn sự thật; PDF chính sách mới là nguồn tham chiếu. Khi evidence không đủ, hệ thống phải nói rõ giới hạn thay vì đoán.”

### Slide 7 — Ticketing và schema

**Trên slide**

Các intent:

- `rent_payment`
- `lease_policy`
- `maintenance`
- `general_inquiry`
- `unknown`

Các mức urgency: `low`, `medium`, `high`, `critical`.

Ví dụ luật phân loại:

- “cháy”, “rò rỉ”, “nguy hiểm” → maintenance / critical.
- “sửa”, “hỏng”, “bảo trì” → maintenance / high.
- “phí”, “thanh toán”, “tiền” → rent_payment / medium.
- “nội quy”, “quy định” → lease_policy / low.

**Lời thoại**

“Trong Week 1, classification là deterministic rule-based để dễ giải thích và kiểm thử. Khi có dữ liệu thật, có thể thay bằng mô hình hoặc policy engine, nhưng vẫn giữ schema và bước validation.”

### Slide 8 — API và cách chạy demo

**Trên slide**

```bash
PYTHONPATH=src python3 -m property_assistant.retrieval.ingest
PYTHONPATH=src python3 -m property_assistant.server --host 127.0.0.1 --port 8000
```

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"NỘI QUY CHUNG CƯ","session_id":"demo-1"}'
```

**Lời thoại**

“Đầu tiên nhóm ingest tài liệu, sau đó khởi động server. Health check chứng minh service hoạt động. Request `/ask` trả về answer, citations, ticket draft và cờ human review.”

### Slide 9 — Kịch bản demo trực tiếp

**Demo 1: câu hỏi có căn cứ**

```text
Nội quy chung cư quy định những gì về an ninh và kiểm soát ra vào?
```

Kỳ vọng cần chỉ ra trên màn hình:

- Có câu trả lời/excerpts.
- `source` là `SRC_policy.pdf`.
- Có `page` và `score`.
- Ticket intent là `lease_policy`, urgency là `low`.

**Demo 2: yêu cầu bảo trì khẩn cấp**

```text
Có rò rỉ nước nguy hiểm trong căn hộ, cần hỗ trợ ngay.
```

Kỳ vọng:

- intent `maintenance`.
- urgency `critical`.
- `needs_human_review: true`.

**Demo 3: không có căn cứ**

```text
xyzzy-not-a-policy-term
```

Kỳ vọng:

- citations rỗng.
- Không tuyên bố đã xác minh chính sách.
- Bật human review.

**Lưu ý khi demo**

Không dùng câu hỏi tiếng Anh “How can I pay my rent?” để minh họa retrieval hiện tại: bộ chính sách mẫu là tiếng Việt nên baseline lexical không đảm bảo lấy được citation cho câu này. Có thể dùng câu tiếng Việt tương đương hoặc trình bày đây là hạn chế cần cải thiện.

### Slide 10 — Kiểm thử và đánh giá

**Trên slide**

Các nhóm test đã có:

- Schema: Request và TicketDraft hợp lệ.
- Retrieval: giữ source/page; không claim khi không có policy term.
- Workflow: trả về answer, ticket và đúng intent.
- Ticketing: draft được validate.
- Server: `/health` trả về `status: ok`.

Đánh giá baseline:

- Runner đọc `evaluation/questions.jsonl`.
- Đo citation count, grounded answer, expected/actual intent.
- Có nhánh mở rộng RAGAS: faithfulness, answer relevancy, context precision khi cấu hình model/key.

**Trạng thái trung thực cần nói**

- Ingest đã chạy: 145 chunks.
- Evaluation mẫu hiện phân loại `rent_payment` đúng, nhưng citation count = 0 do câu hỏi tiếng Anh lệch ngôn ngữ tài liệu.
- `pytest` chưa chạy được trong môi trường hiện tại vì chưa có lệnh `pytest`; cần cài dev dependency và chạy lại trước khi báo cáo tỷ lệ pass.

### Slide 11 — Làm việc nhóm và quản lý repo

**Trên slide**

Phân chia đề xuất để trình bày:

- Retrieval/data: ingest, chunking, search, citation.
- Workflow/AI: graph, answer grounding, fallback.
- Ticketing/API: classify, validate, server/UI.
- QA/evaluation: test cases, evaluation runner, demo script.

**Bằng chứng cần bổ sung trước khi thuyết trình**

- Tên thành viên gắn với module/commit cụ thể.
- Ảnh hoặc log `git log --stat`.
- Cập nhật `docs/contribution-log.md` thay cho dòng “Team / Initial skeleton”.

**Lời thoại**

“Repo hiện đã có ranh giới module rõ, nhưng contribution log mới ghi nhận skeleton chung. Vì tiêu chí C5 chấm bằng chứng phối hợp, nhóm cần cập nhật phần này bằng tên thành viên, phạm vi và commit trước buổi chấm.”

### Slide 12 — Hạn chế, rủi ro và hướng phát triển

**Hạn chế hiện tại**

- Lexical retrieval phụ thuộc từ khóa/ngôn ngữ.
- Rule-based classifier chưa bao phủ hết cách diễn đạt.
- Chưa có ticketing system thật và chưa có SLA timer.
- Chưa xử lý PII, phân quyền, audit log ở mức production.
- Bộ evaluation còn quá nhỏ.

**Roadmap**

1. Bổ sung bộ câu hỏi tiếng Việt/Anh theo intent và tình huống.
2. So sánh lexical với embedding/Chroma bằng cùng test set.
3. Thêm threshold/abstention và human escalation rõ hơn.
4. Tích hợp ticketing thật sau bước phê duyệt.
5. Bổ sung tracing, auth, PII redaction và SLA monitoring.

### Slide 13 — Kết luận

**Trên slide**

- Đã chứng minh được luồng end-to-end của MVP.
- Answer có thể truy ngược về policy source/page.
- Ticket được phân loại và validate, chưa tự gửi.
- Thiết kế sẵn sàng mở rộng từ local baseline lên AI/vector/ticketing thật.

**Lời thoại**

“Giá trị của MVP là tạo một luồng hỗ trợ có kiểm soát: tìm bằng chứng, trả lời có nguồn, tạo ticket nháp và yêu cầu nhân viên kiểm tra khi cần. Nhóm không trình bày đây là hệ thống production; nhóm trình bày rõ phần đã chạy được và phần cần phát triển tiếp.”

## 3. Bảng đối chiếu tiêu chí chấm C1–C6

| Tiêu chí | Nội dung cần thể hiện | Slide/bằng chứng |
|---|---|---|
| C1 — Bài toán nghiệp vụ | Nhu cầu, mục tiêu, phạm vi, tiêu chí thành công | 1–3 |
| C2 — Thiết kế & triển khai | Kiến trúc, data flow, module, cách chạy/demo | 4–9 |
| C3 — Phạm vi kiến thức | RAG, chunking, retrieval, schema, LangGraph/fallback, rule-based classification | 5–8 |
| C4 — Kiểm thử & đánh giá | Test case có ý nghĩa, evaluation baseline, hạn chế đo lường | 10 |
| C5 — Làm việc nhóm | Ownership, repo, commit, contribution log | 11 |
| C6 — Thuyết trình & demo | Lời thoại ngắn, demo 3 tình huống, trả lời giới hạn rõ ràng | 9, 12–13 |

## 4. Câu hỏi phản biện có thể gặp

**Hỏi: Vì sao không để LLM trả lời trực tiếp?**

Đáp: Vì chính sách là nguồn cần kiểm chứng. Retrieval cung cấp context và citation; LLM chỉ là lớp diễn đạt tùy chọn. Khi không có evidence, hệ thống chuyển human review.

**Hỏi: RAG có bảo đảm không hallucinate không?**

Đáp: Không có bảo đảm tuyệt đối. MVP giảm rủi ro bằng context-only prompt, citation, threshold retrieval và cơ chế abstain khi không tìm thấy context. Cần thêm evaluation và guardrail để tiến tới production.

**Hỏi: Vì sao câu hỏi tiếng Anh không có citation?**

Đáp: Baseline hiện là lexical token overlap, còn tài liệu mẫu chủ yếu tiếng Việt. Đây là hạn chế đã quan sát được; hướng xử lý là bổ sung dữ liệu song ngữ, chuẩn hóa truy vấn hoặc dùng multilingual embeddings.

**Hỏi: Ticket đã được gửi đi chưa?**

Đáp: Chưa. Hệ thống chỉ tạo `TicketDraft`, validate schema và đánh dấu cần nhân viên kiểm tra. Đây là chủ ý an toàn trong phạm vi MVP.

**Hỏi: Nếu có sự cố cháy/rò rỉ thì sao?**

Đáp: Rule hiện tại gán `maintenance/critical`, nhưng chưa thay thế quy trình khẩn cấp thực tế. Production cần escalation tới hotline/đội vận hành và SLA policy được phê duyệt.

## 5. Checklist trước giờ thuyết trình

- [ ] Cài dev dependency và chạy `pytest -q`; lưu kết quả.
- [ ] Ingest lại dữ liệu và kiểm tra 145 chunks hoặc số liệu mới nhất.
- [ ] Chạy server, thử `/health` và `/ask`.
- [ ] Chuẩn bị ảnh màn hình response có citation/page.
- [ ] Chuẩn bị sẵn 3 câu hỏi demo ở Slide 9.
- [ ] Bổ sung tên thành viên và commit vào contribution log.
- [ ] Cập nhật `evaluation/questions.jsonl` bằng câu hỏi tiếng Việt tương ứng.
- [ ] Không đưa API key, PII hoặc hợp đồng thật vào slide/repo.
