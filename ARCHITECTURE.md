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
| STT | OpenAI `gpt-4o-transcribe` | Tiếng Việt | Giữ nguyên model để so sánh các mốc chờ trên cùng đầu vào tiếng Việt. |
| LLM | OpenAI `gpt-4.1-mini` | Temperature 0.3, tối đa 300 token | Hỗ trợ gọi công cụ tra cứu. Giới hạn độ dài để câu trả lời dễ nghe. |
| TTS | OpenAI `gpt-realtime-2.1-mini` | Giọng marin, tốc độ 1.0 | Giữ cùng giọng và tốc độ đọc trong mọi lượt thử. |
| VAD / turn-taking | Silero VAD và Smart Turn | Confidence 0.7, cho phép ngắt lời, mốc ban đầu 0.2 s | Thử ba mốc im lặng để xem bot có cắt lời khi người nói ngập ngừng hay không. |
| Knowledge base | 20 mục trong [FAQ](knowledge/faq.md), nguồn ở mục 1 | `KB_TOP_K=3`, `KB_MIN_SCORE=0.24` | Loại kết quả nhầm về lệ phí hộ chiếu, giữ được các câu tạm trú có điểm thấp. |

## 3. Grounding và an toàn

[System prompt](src/voice_agent/prompts.py) yêu cầu trả lời bằng tiếng Việt, tối đa ba câu ngắn
trừ khi người dùng muốn nghe thêm. Tránh bảng, Markdown và emoji. Với lời chào, cảm ơn và
tạm biệt, bot có thể đáp trực tiếp. Nếu nghe không rõ, bot cần hỏi lại.

Với câu hỏi kiến thức, LLM phải gọi `search_knowledge` trước và chỉ dùng nội dung trả về.
Khi `found=false`, bot nói “Xin lỗi, mình chưa có thông tin này trong tài liệu.” rồi gợi ý
chủ đề khác. Đây là chỉ dẫn cho mô hình. Khi nghe lại cần kiểm tra cả việc gọi công cụ
và câu trả lời vì mô hình có thể bỏ qua bước tra cứu.

Log công cụ chứa truy vấn, trạng thái tìm thấy và điểm cao nhất. Transcript lưu lời hai bên
ở máy cục bộ. Không đọc dữ liệu cá nhân khi thử, không ghi API key vào log, không đưa bản ghi
âm hay transcript đầy đủ lên Git. Xóa thông tin nhận diện khỏi mọi trích đoạn báo cáo.

**CP3.** Lệnh `voice-agent eval` kiểm tra mục đứng đầu hoặc yêu cầu không có kết quả
cho câu ngoài phạm vi. Với [20 câu](eval/questions.json), ngưỡng 0.20 đạt 19/20.
Câu 14 hỏi phí cấp lại hộ chiếu nhưng khớp mục lệ phí thường trú với điểm 0.22.
Ở ngưỡng 0.24, kết quả là `Retrieval accuracy: 100% (20/20)` gồm 17 câu đúng mục
và 3 câu ngoài phạm vi được loại. Câu 12 chỉ đạt khoảng 0.25 nên tăng ngưỡng thêm có
thể loại nhầm câu hợp lệ. Bộ này đã dùng để chỉnh ngưỡng, chưa đánh giá khả năng
nhận dạng giọng nói hoặc chất lượng câu trả lời cuối cùng.

## 4. Thí nghiệm tuning

Dùng câu 1–5 trong `eval/questions.json` theo cùng thứ tự cho mỗi cấu hình. Bốn câu đầu
lần lượt hỏi về tạm trú, thường trú, lưu trú và tạm vắng. Câu đổi giấy phép lái xe cần
được từ chối. Giữ ngưỡng tra cứu 0.24 và các tham số mục 2, chỉ đổi `VAD_STOP_SECS`.

Bấm giờ từ cuối lời người hỏi đến âm đầu tiên của bot. Tính trung bình 5 lượt, đếm
lượt bot nói khi người dùng chưa dứt câu và chấm câu trả lời theo FAQ. Dùng TTFB từng
dịch vụ để phân tích thêm. Một lượt có thể gọi LLM hai lần. Mốc VAD chỉ điều chỉnh
khi nào bắt đầu kiểm tra hết lượt. Smart Turn vẫn có thể chờ thêm nếu dự đoán câu chưa xong.
Số đo CP1 của Lĩnh dùng bộ câu khác nên không đưa vào bảng so sánh.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | VAD 0.2 s (gốc) | TODO | TODO | TODO | TODO |
| 1 | VAD 0.6 s | TODO | TODO | TODO | TODO |
| 2 | VAD 1.0 s | TODO | TODO | TODO | TODO |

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

Môi trường kiểm tra offline trên Windows dùng Python 3.11.0 và `pipecat-ai` 1.18.0.
Các model được liệt kê ở mục 2. Từ thư mục gốc của repo, dùng PowerShell với môi trường
ảo đã cài và file `.env` chứa key riêng.

```powershell
.\.venv\Scripts\voice-agent.exe eval
.\.venv\Scripts\voice-agent.exe check --online
$env:VAD_STOP_SECS = "0.2"
.\.venv\Scripts\voice-agent.exe run
```

Mở http://localhost:7860/client, hỏi đủ 5 câu, dừng server bằng Ctrl+C và chạy lại
hai dòng cuối với 0.6 rồi 1.0. Sau thử nghiệm, chạy
`Remove-Item Env:VAD_STOP_SECS` để dùng lại giá trị trong `.env`.

TODO: Ghi thiết bị, micro và kết nối mạng thực tế khi đo CP4.
