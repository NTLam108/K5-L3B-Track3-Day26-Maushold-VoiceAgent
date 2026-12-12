# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
```

**Luồng xử lý:** trình duyệt gửi âm thanh qua WebRTC. VAD xác định lúc người dùng nói xong, STT chuyển
giọng nói thành chữ, LLM gọi tool `search_knowledge` để tra `knowledge/faq.md` rồi soạn câu trả lời,
TTS đọc câu trả lời và gửi lại qua WebRTC. Từng lượt thoại được ghi vào `logs/transcript-<session>.jsonl`.

**Domain:** thủ tục đăng ký cư trú của công dân Việt Nam ở trong nước, theo Luật Cư trú 2020 đã sửa đổi
bởi Luật 118/2025/QH15 (hiệu lực 01/7/2026). Danh sách văn bản và link tra cứu nằm ở đầu
[`knowledge/faq.md`](knowledge/faq.md).

**Người dùng mục tiêu:** sinh viên, người đi làm thuê trọ và chủ nhà trọ, cần hỏi nhanh điều kiện, hồ sơ,
thời hạn, lệ phí trước khi làm thủ tục.

**Trong phạm vi (20 mục):**

- Tạm trú: khi nào phải đăng ký, hồ sơ, nơi nộp, thời hạn, lệ phí, gia hạn, bị xóa đăng ký.
- Thường trú: nhà thuê, nhà riêng, nhập hộ về với người thân, trẻ em, chuyển chỗ ở, tách hộ.
- Thông báo lưu trú, khai báo tạm vắng, giấy xác nhận cư trú CT07, mức phạt với cá nhân.

**Ngoài phạm vi:** cư trú của người nước ngoài; hộ chiếu, căn cước, kết hôn, đất đai; tư vấn tranh chấp
hoặc hồ sơ cá nhân cụ thể; mọi chủ đề không liên quan (giá vàng, thời tiết). Agent phải từ chối và gợi ý
chủ đề khác. Agent chỉ cung cấp thông tin tham khảo, không thay thế cơ quan công an.

**Giới hạn theo thời gian:** nội dung tra cứu ngày 12/12/2026. Chính sách miễn lệ phí qua VNeID hết hiệu
lực sau 31/12/2026, sau ngày này phải cập nhật lại các mục về lệ phí.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | TODO | TODO | TODO |
| LLM | TODO | TODO | TODO |
| TTS | TODO | TODO | TODO |
| VAD / turn-taking | TODO | TODO | TODO |
| Knowledge base | TODO (số mục, nguồn) | `KB_TOP_K`, `KB_MIN_SCORE` | TODO |

## 3. Grounding và an toàn

TODO: system prompt bắt buộc điều gì; khi nào gọi tool; xử lý `found=false`; cách tránh
LLM trả lời ngoài tài liệu; thông tin nào không ghi vào log.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | TODO | TODO | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | TODO | TODO |
| Provider lỗi 401/429/timeout | TODO | TODO |
| Người dùng im lặng lâu | TODO | TODO |

## 6. Reproducibility

TODO: phiên bản Python, `pipecat-ai`, model, lệnh chạy, phần cứng/mạng khi đo latency.
