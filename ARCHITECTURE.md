# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

```text
Mic → WebRTC → VAD/STT → GroundedQA → search_knowledge
                               ↓
              Chọn mục FAQ bằng LLM hoặc từ chối
                               ↓
                       TTS → WebRTC → Loa
```

Ở bản sau CP5, chương trình tra cứu trực tiếp câu STT cuối lượt. Mô hình chỉ chọn
mã mục. Bot đọc nguyên văn câu trả lời trong FAQ. Transcript cục bộ nằm ở
`logs/transcript-<session>.jsonl`.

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
| LLM | OpenAI `gpt-4.1-mini` | Temperature 0.3, tối đa 300 token | Chọn mã mục từ kết quả tra cứu. |
| TTS | OpenAI `gpt-realtime-2.1-mini` | Giọng marin, tốc độ 1.0 | Giữ cùng giọng và tốc độ đọc trong mọi lượt thử. |
| VAD / turn-taking | Silero VAD và Smart Turn | `VAD_STOP_SECS=0.2` (chốt sau khi thử 0.2 / 0.6 / 1.0), confidence 0.7, cho phép ngắt lời | Ba mốc đều không cắt lời người hỏi; so sánh phụ thuộc cách xử lý tạp âm ở mục 4. |
| Knowledge base | 20 mục trong [FAQ](knowledge/faq.md), nguồn ở mục 1 | `KB_TOP_K=3`, `KB_MIN_SCORE=0.24` | Loại kết quả nhầm về lệ phí hộ chiếu, giữ được các câu tạm trú có điểm thấp. |
| Xử lý im lặng (bài nâng cao D) | `on_user_turn_idle` của Pipecat + [`idle.py`](src/voice_agent/idle.py) | `USER_IDLE_SECS=15` (0 = tắt) | Người dùng im lặng sau khi bot nói xong thì bot hỏi lại một lần, lần thứ hai chào và đóng phiên thay vì giữ kết nối mãi. |

## 3. Grounding và an toàn

[GroundedQA](src/voice_agent/grounding.py) xử lý riêng lời chào, tạm biệt và câu mơ hồ:
câu chỉ trỏ "cái đó / thủ tục này / việc ấy" mà không nêu chủ đề cư trú thì bot hỏi lại "Bạn
muốn hỏi về thủ tục nào?", hoặc tra kèm chủ đề lượt trước nếu đang có. Với câu hỏi kiến thức, chương trình gọi `search_knowledge` bằng nguyên
văn STT trước khi gọi LLM. Nếu không tìm thấy, hoặc câu có cụm từ chỉ tiền cọc, hộ
chiếu hay giấy phép lái xe, bot từ chối và gợi ý chủ đề cư trú.

Nếu có kết quả, [prompt](src/voice_agent/prompts.py) yêu cầu trả khóa chữ cái của mục (`A`, `B`,
`C`) hoặc `X`. Khóa là chữ, không phải số, vì với câu "gia hạn trước mấy ngày?" mô hình từng trả
`15` (số ngày) thay cho mã mục `1`, xem `docs/EVALUATION.md` mục 6.
Chỉ mã có trong kết quả lần tra này mới được chuyển thành lời đọc từ FAQ. Đầu ra
khác bị từ chối. Lỗi dịch vụ có thông báo thử lại. Cách này hạn chế lời khuyên tự
sinh nhưng vẫn có thể chọn nhầm mục hoặc bỏ sót câu nối tiếp thiếu từ khóa.

Log tra cứu mới ghi trạng thái, số mục và thời gian chọn khi gọi mô hình. Giữ log
và transcript trên máy, ẩn thông tin nhận diện khi trích dẫn, không ghi khóa API.

**CP3.** Lệnh `voice-agent eval` kiểm tra mục đứng đầu hoặc yêu cầu không có kết quả
cho câu ngoài phạm vi. Với [20 câu](eval/questions.json), ngưỡng 0.20 đạt 19/20.
Câu 14 hỏi phí cấp lại hộ chiếu nhưng khớp mục lệ phí thường trú với điểm 0.22.
Ở ngưỡng 0.24, kết quả là `Retrieval accuracy: 100% (20/20)` gồm 17 câu đúng mục
và 3 câu ngoài phạm vi được loại. Câu 12 chỉ đạt khoảng 0.25 nên tăng ngưỡng thêm có
thể loại nhầm câu hợp lệ. Bộ này đã dùng để chỉnh ngưỡng, chưa đánh giá khả năng
nhận dạng giọng nói hoặc chất lượng câu trả lời cuối cùng.

## 4. Thí nghiệm tuning

Hàng 0–2 đo trên pipeline trước khi sửa grounding (LLM gọi tool rồi soạn câu trả lời); hàng 3 đo
trên pipeline hiện tại (`GroundedQA`) với cùng 5 câu. Tất cả tính từ log server và transcript lưu
trên máy của Lâm (`logs/` không commit theo RULES). Thời gian chờ VAD là phần chung của hai
pipeline nên kết luận chọn mốc VAD vẫn áp dụng.

Dùng câu 1–5 trong `eval/questions.json` theo cùng thứ tự cho mỗi cấu hình. Bốn câu đầu
lần lượt hỏi về tạm trú, thường trú, lưu trú và tạm vắng. Câu đổi giấy phép lái xe cần
được từ chối. Giữ ngưỡng tra cứu 0.24 và các tham số mục 2, chỉ đổi `VAD_STOP_SECS`.

Bấm giờ từ cuối lời người hỏi đến âm đầu tiên của bot. Tính trung bình 5 lượt, đếm
lượt bot nói khi người dùng chưa dứt câu và chấm câu trả lời theo FAQ. Dùng TTFB từng
dịch vụ để phân tích thêm. Một lượt có thể gọi LLM hai lần. Mốc VAD chỉ điều chỉnh
khi nào bắt đầu kiểm tra hết lượt. Smart Turn vẫn có thể chờ thêm nếu dự đoán câu chưa xong.
Số đo CP1 của Lĩnh dùng bộ câu khác nên không đưa vào bảng so sánh.

Cách tính từ log server: latency = dòng `Bot started speaking` trừ đi
(thời điểm `User stopped speaking` − TTFB của STT), tức từ lúc âm thanh người hỏi kết thúc
đến âm đầu tiên của bot. Cách tính chi tiết và từng lượt: [`docs/EVALUATION.md`](docs/EVALUATION.md) mục 2.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | VAD 0.2 s (gốc) | 6.7 | 0 | 5 / 5 | Phiên `69f321e1`. Latency từng câu 12.0 / 8.9 / 4.4 / 5.0 / 3.0 s; bỏ câu 1–2 bị tạp âm làm chạy lại thì TB 4.1 s. Không lần nào bot nói chen khi người hỏi chưa dứt câu, nhưng có 7 lượt tạp âm bị STT dịch thành chữ nước ngoài, làm câu 2 phải hỏi lại. Câu 5 từ chối đúng nhưng không gọi tool |
| 1 | VAD 0.6 s | 5.5 | 0 | 5 / 5 | Phiên `22598960`. Latency từng câu 7.6 / 5.7 / 5.3 / 4.6 / 4.3 s (câu 1 log thiếu TTFB của STT nên tính từ lúc STT bắt đầu trừ 0.6 s; với 4 câu kia hai cách tính khớp nhau). Không có lượt tạp âm nào, không bị cắt lời. So với hàng 0 khi bỏ ảnh hưởng tạp âm (4.4 s, tính từ lượt cuối trước khi bot nói), chậm hơn ~1.1 s: 0.4 s do chờ VAD thêm, phần còn lại do STT dao động (câu 1 STT mất 2.6 s). STT nghe "thuê trọ" thành "thấy trọ" nhưng vẫn ra đúng mục. Câu 5 vẫn không gọi tool |
| 2 | VAD 1.0 s | 5.5 | 0 | 5 / 5 | Phiên `309189a5`. Latency từng câu 6.2 / 5.5 / 5.6 / 6.5 / 3.9 s. Không có lượt tạp âm. Câu 4 người hỏi ngừng hơn 1 s giữa câu nên bị tách thành "Đi làm xa bao lâu?" và "thì phải khai báo tạm vắng."; bot không nói chen, Pipecat huỷ lượt suy luận đầu và trả lời trên cả hai đoạn, kết quả đúng. TTFB của STT (đã gồm thời gian chờ VAD) 1.8–2.3 s, so với 0.9–1.4 s ở hàng 0. Câu 5 vẫn không gọi tool |
| 3 | Pipeline `GroundedQA` (bản đang nộp), VAD 0.2 s | 2.8 | 0 | 5 / 5 | Phiên `fea8c283`. Latency từng câu 3.1 / 3.0 / 3.0 / 3.0 / 1.9 s. Mỗi câu chỉ gọi LLM một lần để chọn mục (0.9–1.2 s), câu 5 bị từ chối ngay ở bước tra cứu nên không gọi LLM. STT 1.2–1.5 s, TTS 0.6–0.7 s. Không có lượt tạp âm. Bot đọc nguyên văn mục FAQ nên câu trả lời dài hơn pipeline cũ |

**Cách đọc kết quả.** Mốc 0.2 s có trung bình cả 5 câu là
(12.0 + 8.9 + 4.4 + 5.0 + 3.0) / 5 = 6.66 s, làm tròn 6.7 s. Bỏ hẳn hai câu
đầu do tạp âm thì (4.4 + 5.0 + 3.0) / 3 = 4.13 s, làm tròn 4.1 s. Số 4.4 s
trong nhận xét hàng 1 tính trên cả năm câu nhưng lấy mốc là lượt cuối trước khi bot trả lời
(bỏ thời gian LLM chạy lại vì lượt tạp âm): 4.9 / 4.6 / 4.4 / 5.0 / 3.0 s, trung bình 4.4 s. Ở
hàng 1 và 2 không có lượt tạp âm nên hai cách tính trùng nhau (5.5 s). So cùng cách tính,
0.2 s nhanh hơn 0.6 s và 1.0 s khoảng 1.1 s.

**Quyết định.** Giữ `VAD_STOP_SECS=0.2`. Cả ba mốc đều đúng 5/5 và không lần nào bot nói chen
khi người hỏi chưa dứt câu (Smart Turn vẫn chờ khi đoán câu chưa xong), nên chờ lâu hơn không đổi
được gì: so cùng cách tính, 0.2 s nhanh hơn ~1.1 s, và ở 1.0 s câu ngập ngừng vẫn bị tách đôi
(câu 4). Nếu tính cả thời gian LLM chạy lại vì tạp âm thì 0.2 s chậm nhất (6.7 s); tạp âm chỉ xuất
hiện ở phiên 0.2 s, và thời gian chờ VAD không quyết định một đoạn tạp âm có thành lượt hay không,
nên đó là rủi ro môi trường, xử lý bằng `VAD_CONFIDENCE` hoặc lọc transcript. Trade-off: người hỏi
hay ngập ngừng có thể dùng 0.6 s, chậm hơn ~1 s. Mỗi mốc chỉ 5 câu và STT dao động 0.9–2.6 s, nên
đây là kết luận định tính.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Offline: 3/3 câu ngoài phạm vi trả `found=false` (`voice-agent eval`). Pipeline cũ, bằng giọng: 5/6 từ chối đúng; **sai 1** ở câu tiền cọc (LLM không gọi tool, tự đưa lời khuyên). Pipeline hiện tại, bằng giọng (phiên `fea8c283`): 2/2 từ chối đúng, gồm chính câu tiền cọc (`found=false`, không gọi LLM, 1.9 s), xem `docs/EVALUATION.md` mục 7 |
| STT nghe sai / câu mơ hồ | Hỏi lại "Bạn muốn hỏi về thủ tục nào?" khi câu chỉ trỏ "cái đó / thủ tục này" mà không nêu chủ đề (`GroundedQA`); transcript tạp âm không khớp mục nào thì từ chối | Pipeline cũ, bằng giọng: "Cái đó là thế nào?" → bot hỏi lại; "thuê trọ" nghe thành "thấy rõ" vẫn ra đúng mục. Pipeline hiện tại, bằng văn bản: "Cái đó làm thế nào?", "Thủ tục này mất bao lâu?" → hỏi lại (`docs/EVALUATION.md` mục 6, `tests/test_grounding.py`). Bằng giọng: **chưa đạt**, STT nghe "Cái đó" thành "Ta đó" nên câu không khớp mẫu và bị từ chối thay vì hỏi lại. Bù lại, STT nghe "Em thuê trọ… tạm trú" thành "Em kê cho chị… tạp chú" vẫn ra đúng mục |
| Người dùng ngắt lời | `ALLOW_INTERRUPTIONS=true`: bot dừng phát ngay, nghe câu mới; transcript ghi `interrupted=true` cho lượt bị ngắt | Có (video, phiên `5719d671`): bot đọc mức phạt từ 17:47:17, người dùng chen lúc 17:47:22, lượt đó ghi `interrupted=true`, bot trả lời câu mới về lệ phí. Pipeline hiện tại (phiên `fea8c283`): tương tự, ngắt lúc đọc mức phạt, bot đọc mục lệ phí sau 2.5 s. Đi kèm rủi ro: tạp âm cũng ngắt được bot (2 lượt ở phiên `69f321e1`) |
| Provider lỗi 401/429/timeout | `voice-agent check --online` gọi thử API trước khi chạy và báo rõ provider lỗi | 401: đã thử với key sai, kết quả `✗ openai: key bị từ chối (HTTP 401)`, mã thoát 1. 429/timeout chưa thử |
| Người dùng im lặng lâu | Sau `USER_IDLE_SECS` (15 s) bot hỏi "Bạn còn câu hỏi nào không?"; im lặng lần hai thì chào và đóng phiên (bài nâng cao D) | Logic: 10 test trong `tests/test_idle.py` đạt. Bằng giọng, từ log: phiên `5719d671` (pipeline cũ, sau đoạn video được chia sẻ) và phiên `fea8c283` (pipeline hiện tại) đều hỏi lại sau 15.0 s, chào sau thêm 15.0 s, `EndFrame` đóng pipeline. Trước bài D, Pipecat chỉ huỷ pipeline im lặng sau 300 s |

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

Đo bằng giọng (hàng 0 mục 4, `docs/EVALUATION.md`, video) trên máy của Lâm: laptop ASUS,
Windows 11 Home, Python 3.12.6, `pipecat-ai` 1.18.0, client web tại `localhost:7860/client`.
Micro: micro của tai nghe. Mạng: Wi-Fi VinUni AI.20K.
