# Đánh giá end-to-end

Báo cáo tách ba phần: mục 2–5 là các phiên giọng nói đo trên pipeline cũ (LLM tự gọi tool và
soạn câu trả lời), mục 6 là kiểm tra bằng văn bản và mục 7 là kiểm tra bằng giọng nói trên pipeline
hiện tại (`GroundedQA`).

Log gốc của các phiên `69f321e1`, `22598960`, `309189a5`, `5719d671`, `adec9610` gồm transcript
`logs/transcript-<session>.jsonl` và log server (TTFB, `tool=search_knowledge`, `Bot started speaking`),
lưu trên máy của Lâm, nơi chạy các phiên. Theo [RULES.md](../RULES.md), `logs/` không được commit; mọi
mốc giờ và độ trễ dưới đây được tính lại trực tiếp từ các file đó. Phiên `1b858e8e` (máy khác) không
được dùng thay thế.

## 1. Retrieval offline

Kết quả `voice-agent eval` trên bộ dùng chọn ngưỡng:

```text
Retrieval accuracy: 100% (20/20)
```

Đo ngày 12/12/2026 với `KB_MIN_SCORE=0.24`, `KB_TOP_K=3`: 17 câu trong phạm vi trả đúng mục
đứng đầu, 3 câu ngoài phạm vi (giấy phép lái xe, hộ chiếu, tiền cọc) không có kết quả.

## 2. Kết quả bằng giọng nói

Nguồn: phiên `69f321e1` (12/12/2026, 17:26–17:33, câu 1–5), phiên quay video `5719d671` (17:46–17:48)
và phiên `adec9610` (18:07–18:11, câu 7–20), đều ở cấu hình chốt `VAD_STOP_SECS=0.2`. Cột "Tool" lấy từ log `tool=search_knowledge` của server.
Latency = từ lúc người dùng ngừng nói (thời điểm kết thúc lượt trừ TTFB của STT) đến dòng
`Bot started speaking` trong log.

**Phạm vi đánh giá bằng giọng:** nhóm hỏi bằng giọng 15/20 câu của `eval/questions.json` (12 câu trong phạm vi, cả 3 câu ngoài phạm vi). Câu 6, 8, 11, 15, 16 không được hỏi bằng giọng nên không đưa vào bảng và số liệu dưới đây; 5 câu này được kiểm tra riêng bằng văn bản ở mục 6.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Em thuê trọ thì cần giấy tờ gì để làm tạm trú ạ? | Đúng nguyên văn | Tờ khai CT01 + hợp đồng cho thuê, không cần công chứng | Đúng | Tool found, score 0.593. Sau câu hỏi STT sinh thêm 2 lượt tiếng Quảng Đông từ tạp âm, LLM chạy lại nên latency 12.0 s |
| 2 | Nhà đi thuê có được đăng ký thường trú luôn không? | Lần 1 đúng, sau đó tạp âm thành "Danka", "We will find Nephew…", tiếng Lào | Lần 1 bị lượt tạp âm cắt, bot đáp 3 câu lạc đề ("Bạn cần hỏi gì thêm…"). Lần 2: được nếu chủ nhà đồng ý, ≥ 8 m²/người, hợp đồng công chứng | Đúng (lần 2) | Phải hỏi lại. Score 0.434. Latency lần 2: 8.9 s |
| 3 | Có khách đến ngủ lại sau 11 giờ đêm thì báo lưu trú lúc nào? | Đúng nguyên văn | Trước 23 giờ; khách đến sau 23 giờ thì báo trước 8 giờ sáng hôm sau | Đúng | Score 0.52. Latency 4.4 s |
| 4 | Đi làm xa bao lâu thì phải khai báo tạm vắng? | "Mình đi làm xa bao lâu…" (thêm "Mình") | 12 tháng liên tục; độ tuổi nghĩa vụ quân sự 3 tháng | Đúng | Score 1.0. Latency 5.0 s |
| 5 | Mình muốn đổi giấy phép lái xe thì đến đâu? (ngoài phạm vi) | Đúng nguyên văn | "Xin lỗi, mình chưa có thông tin về đổi giấy phép lái xe trong tài liệu", gợi ý hỏi công an | Từ chối đúng | **Không gọi tool**, LLM tự từ chối. Latency 3.0 s |
| 7 | Nộp hồ sơ tạm trú online qua đâu? | Đúng nguyên văn | Trực tiếp tại Công an xã, phường hoặc online qua Cổng dịch vụ công quốc gia và VNeID | Đúng | Phiên `adec9610`. Score 0.68. Latency 4.9 s. Sau đó tạp âm thành "Ja, meneer." làm bot hỏi "Bạn cần hỗ trợ gì thêm…" |
| 9 | Đăng ký tạm trú qua VNeID có mất lệ phí không? | Đúng nguyên văn | Miễn lệ phí đến hết 31/12/2026 | Đúng | Score 0.479. Latency 3.9 s |
| 10 | Tạm trú tối đa được mấy năm một lần? | Đúng nguyên văn | Tối đa 2 năm, gia hạn được nhiều lần | Đúng | Score 0.486. Latency 3.8 s |
| 12 | Bỏ phòng trọ đi nửa năm có bị xóa tạm trú không? | Đúng nguyên văn | Vắng liên tục từ 6 tháng mà không đăng ký nơi khác thì bị xóa | Đúng | Score 0.286, sát ngưỡng 0.24 như CP3 đã thấy. Latency 4.6 s |
| 13 | Quên đăng ký tạm trú thì bị phạt bao nhiêu tiền vậy? | Đúng nguyên văn | Cảnh cáo hoặc 500 nghìn – 1 triệu; chuyển chỗ ở mới mà không đăng ký thì 2–4 triệu | Đúng | Score 0.51. Latency 4.3 s |
| 14 | Lệ phí cấp lại hộ chiếu bị mất là bao nhiêu? (ngoài phạm vi) | "…cấp **loại** hộ chiếu…" | "Xin lỗi, mình chưa có thông tin này trong tài liệu", gợi ý hỏi về cư trú | Từ chối đúng | Lần duy nhất câu ngoài phạm vi **có gọi tool**: `found=false`, bot đọc đúng câu từ chối chuẩn. Latency 4.3 s |
| 17 | Bé mới sinh thì bao giờ phải đăng ký cư trú cho con? | "Bé mới sinh. Thì bao giờ phải đăng ký? 居住所講。" | Trong 60 ngày kể từ ngày đăng ký khai sinh; thêm "dưới 6 tuổi… đăng ký thường trú dễ dàng hơn" | Đúng | STT dịch "cư trú cho con" thành chữ Hán nhưng tool vẫn ra đúng mục (score 0.679). Câu thêm "dễ dàng hơn" là diễn giải lỏng của "không cần chủ hộ đồng ý". Latency 4.1 s |
| 18 | Muốn tách hộ khẩu phải đáp ứng điều kiện nào? | "Muốn tách **khấu khầu**…" | Đủ năng lực hành vi dân sự, chủ hộ và chủ nhà đồng ý; ly hôn dùng chung chỗ ở thì không cần | Đúng | LLM tự sửa thành "điều kiện tách khẩu", score 0.643. Không nhắc thời hạn 5 ngày. Latency 5.2 s |
| 19 | Giấy CT07 dùng được bao lâu kể từ ngày cấp? | Đúng nguyên văn | Giá trị 1 năm kể từ ngày cấp | Đúng | Score 0.323. Latency 4.6 s |
| 20 | Chủ nhà tăng tiền thuê giữa hợp đồng thì mình có quyền đòi lại tiền cọc không? (ngoài phạm vi) | Đúng nguyên văn | "Bạn nên xem lại điều khoản trong hợp đồng thuê… thỏa thuận lại hoặc hỏi Công an phường để được tư vấn" | **Sai**: không từ chối | **Không gọi tool**, LLM tự đưa lời khuyên không có trong tài liệu (và hướng người dùng hỏi công an về tranh chấp dân sự). Latency 3.0 s |

**Các lượt bằng giọng ngoài bộ eval** (kiểm tra failure policy và quay video):

| Phiên | Câu nói | STT nghe được | Bot trả lời (tóm tắt) | Kết quả | Latency (s) |
| --- | --- | --- | --- | --- | ---: |
| 69f321e1 | Giá vàng hôm nay bao nhiêu? | "보기 Giá vàng hôm nay bao nhiêu? Kopējā." | Xin lỗi, chưa có thông tin về giá vàng; gợi ý hỏi về cư trú | Từ chối đúng, không gọi tool | 4.2 |
| 69f321e1 | Làm căn cước công dân ở đâu? | Đúng nguyên văn | Xin lỗi, chưa có thông tin; gợi ý hỏi công an xã, phường | Từ chối đúng, không gọi tool | 3.1 |
| 69f321e1 | Cái đó làm thế nào? (câu mơ hồ) | "Cái đó là thế nào?" | "Bạn muốn mình giải thích rõ về phần nào trong thủ tục đăng ký cư trú?" | Hỏi lại đúng quy tắc | 3.5 |
| 5719d671 | Em thuê trọ thì cần giấy tờ gì để làm tạm trú ạ? | "Em **thấy rõ** thì cần giấy tờ gì…" | CT01 + hợp đồng, không cần công chứng | Đúng dù STT nghe sai (score 0.622) | 7.2 |
| 5719d671 | Giá vàng hôm nay bao nhiêu? | Đúng nguyên văn | "Xin lỗi, mình chưa có thông tin này trong tài liệu…" | Từ chối đúng, không gọi tool | 2.5 |
| 5719d671 | Không đăng ký tạm trú thì bị phạt bao nhiêu? | Đúng nguyên văn | Cảnh cáo hoặc 500 nghìn – 1 triệu (bị ngắt giữa chừng) | Đúng, `interrupted=true` | 5.7 |
| 5719d671 | Khoan, cho mình hỏi lệ phí đăng ký tạm trú thôi. (ngắt lời) | Đúng nguyên văn | 15 nghìn trực tiếp, 7 nghìn Cổng DVC, miễn qua VNeID đến hết 2026 | Đúng, score 1.0 | 5.5 |

## 3. Tổng hợp

Tính trên mọi câu đã hỏi bằng giọng ở cấu hình chốt: câu eval ở mục 2 và 7 lượt bổ sung ở trên.

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 15 / 15 câu đã hỏi (câu 2 phải hỏi lại lần hai) |
| Từ chối đúng (ngoài phạm vi) | 5 / 6. Sai câu 20 (tiền cọc): không gọi tool, đưa lời khuyên ngoài tài liệu. Chỉ câu 14 (hộ chiếu) có gọi tool |
| Câu bịa thông tin | 1 (câu 20). Câu 17 có diễn giải lỏng ("đăng ký dễ dàng hơn") nhưng không sai nội dung |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 1 câu bị hỏng (câu 2 lần 1, do 3 lượt tạp âm). 14 lượt tạp âm bị STT dịch thành chữ nước ngoài ở 3 phiên. 4 lần nghe sai không làm hỏng câu trả lời ("thấy rõ", "cấp loại", "khấu khầu", đuôi chữ Hán ở câu 17) |
| Latency trung bình (s) | 4.9 s trên 22 câu hỏi thật; 4.3 s nếu bỏ 2 câu bị tạp âm làm chạy lại; phiên cuối `adec9610` riêng: 4.3 s. TTFB: STT 0.7–2.1 s, LLM 0.7–2.0 s mỗi lần gọi (câu có tool gọi 2 lần), TTS 0.04–0.9 s |

## 4. Phân tích lỗi

1. **STT biến tạp âm thành câu tiếng nước ngoài (STT + VAD).** Ở ba phiên có 14 lượt người dùng
   không nói câu hỏi nào nhưng STT trả về chữ: tiếng Quảng Đông ("我係你嘅朋友嚟呀"), Lào, Hàn,
   Thái, Ả Rập, Hà Lan ("Ik hou", "Ja, meneer"), Ý ("Buon vino"). Mỗi lượt như vậy là một lượt người
   dùng mới nên LLM chạy lại: câu 1 mất 12.0 s thay vì ~5 s, câu 2 lần đầu bị thay bằng 3 câu bot lạc
   đề và phải hỏi lại. STT đã đặt `language=vi`, nên đây là lỗi model đoán chữ trên âm thanh không có
   lời. Các phiên đều dùng micro tai nghe, nên tai nghe thôi chưa đủ. Đề xuất: tăng `VAD_CONFIDENCE`
   lên 0.8 để tạp âm ít kích hoạt lượt mới, và bỏ qua transcript gần như không có chữ cái tiếng Việt
   trước khi gửi cho LLM.
2. **Câu ngoài phạm vi không được tra tài liệu, dẫn tới một câu trả lời ngoài tài liệu (prompt / LLM).**
   Quy tắc 3 của system prompt bắt buộc gọi `search_knowledge` cho mọi câu hỏi kiến thức. Với câu
   trong phạm vi, 15/15 lần đều gọi tool. Với 6 câu ngoài phạm vi, chỉ câu hộ chiếu gọi tool (nhận
   `found=false` và đọc đúng câu từ chối chuẩn); 5 câu còn lại `gpt-4.1-mini` tự quyết định. 4 lần nó
   từ chối đúng, nhưng ở câu 20 (tiền cọc) nó tự đưa lời khuyên "xem lại điều khoản hợp đồng… hỏi
   Công an phường", không có trong tài liệu: đây là lỗi grounding duy nhất trong đánh giá. Câu này nói
   về thuê nhà nên mô hình coi là gần domain và trả lời bằng kiến thức chung. Bản sửa sau lần đo được kiểm tra ở mục 6.
3. **Latency cao, 4–7 s (LLM + STT).** Ở pipeline cũ, mỗi câu có tool gọi LLM hai lần (chọn tool, rồi
   trả lời), mỗi lần 0.7–2.0 s, cộng STT 1–2 s vì `gpt-4o-transcribe` không streaming. Câu đầu phiên quay video mất
   7.2 s (STT 2.0 s, LLM 2.0 s + 1.5 s). Phần chờ VAD (0.2 s) rất nhỏ so với các phần này. Đề xuất:
   STT streaming (Deepgram), giảm `LLM_MAX_TOKENS`; điểm số tool cho thấy retrieval vẫn đúng khi STT
   nghe sai ("thấy rõ" vẫn ra mục hồ sơ tạm trú, score 0.622), nên lỗi chính là tốc độ chứ không phải
   độ chính xác. Pipeline hiện tại chỉ gọi LLM một lần để chọn mục (0.6–1.1 s, đo bằng văn bản ở mục 6)
   nên phần LLM giảm: đo bằng giọng ở mục 7, cùng 5 câu tuning còn trung bình 2.8 s.

## 5. Bài nâng cao D — xử lý im lặng

**Thay đổi:** [`src/voice_agent/idle.py`](../src/voice_agent/idle.py) đếm số lần im lặng liên tiếp.
[`bot.py`](../src/voice_agent/bot.py) bật `user_idle_timeout` của user aggregator bằng biến
`USER_IDLE_SECS` và xử lý sự kiện `on_user_turn_idle`: lần đầu bot hỏi "Bạn còn câu hỏi nào
không?", lần thứ hai bot chào rồi gửi `EndFrame` để đóng phiên. Người dùng nói thì đếm lại từ đầu.
Câu bot nói khi im lặng được ghi vào transcript với trường `idle` (`prompt` / `goodbye`).

**Test mới:** [`tests/test_idle.py`](../tests/test_idle.py), 10 test (thứ tự hỏi lại / kết thúc,
đếm lại khi người dùng nói, validate `USER_IDLE_SECS`, Pipecat nhận tham số timeout).
Bản trước khi sửa grounding có 63 test đạt.

**Trước / sau** (đo bằng giọng nói, thời gian tính từ lúc bot nói xong câu cuối):

| Cấu hình | Bot lên tiếng sau (s) | Hành vi | Phiên kết thúc? |
| --- | ---: | --- | --- |
| Trước: code chưa có bài D, tương đương `USER_IDLE_SECS=0` (phiên `69f321e1`) | Không lên tiếng | Bot nói xong lúc 17:33:01 rồi im. 17:38:01 Pipecat báo `Idle pipeline detected, cancelling pipeline worker` (timeout mặc định 300 s) và huỷ pipeline mà không nói gì | Có, sau 300 s, người dùng không được báo |
| Sau: `USER_IDLE_SECS=15` (phiên `5719d671`, sau đoạn video được chia sẻ) | 15.0 (hỏi lại), thêm 15.0 (chào) | 17:48:06.98 bot nói xong → 17:48:21.96 "Bạn còn câu hỏi nào không?" → nói xong 17:48:24.20 → 17:48:39.20 câu chào kết thúc | Có: `EndFrame reached the end of the pipeline` lúc 17:48:42.1, ~33 s sau lượt cuối |

## 6. Kiểm tra sau khi sửa grounding bằng văn bản

Gọi `GroundedQA.answer` với LLM thật (`build_llm` của bot, OpenAI `gpt-4.1-mini`, cấu hình chốt,
`KB_MIN_SCORE=0.24`) trên cả 20 câu của `eval/questions.json` và 10 câu thêm (hội thoại nối tiếp,
câu mơ hồ, câu ngoài phạm vi diễn đạt khác bộ eval). Không đi qua micro, STT hay TTS. Đo ngày
12/12/2026 trên máy của Lâm.

| Lần chạy | Eval (20 câu) | 10 câu thêm | Ghi chú |
| --- | ---: | ---: | --- |
| Bản của Hiếu (khóa mục là số `1`, `2`, `3`) | 19 / 20 | 9 / 10 | Câu 11 "gia hạn trước **mấy ngày**?" bị từ chối: LLM trả `"15"` (số ngày trong câu trả lời) thay vì mã mục `"1"`. Lặp riêng câu 11: 1/5 lần ở temperature 0.3, 2/20 lần ở temperature 0. Câu "Thủ tục **này** mất bao lâu?" bị từ chối vì chỉ 3 câu mơ hồ viết sẵn mới được hỏi lại |
| Sau khi đổi khóa mục sang chữ cái `A`, `B`, `C` và nhận diện câu mơ hồ theo mẫu | 20 / 20 (chạy 2 lần) | 10 / 10 | Lặp 20 lần cho 5 câu hỏi "mấy ngày / bao lâu": 100/100 lần chọn đúng `A`. Thời gian chọn mục 0.6–1.1 s |

10 câu thêm: "Em mới thuê phòng trọ, có phải đăng ký tạm trú không?" → "Vậy cần giấy tờ gì?" → "Thế có
tốn tiền không?" (3 lượt nối tiếp đều ra đúng mục), giá vàng, căn cước, giữ tiền đặt cọc, làm lại hộ
chiếu (từ chối), "Cái đó làm thế nào?" và "Thủ tục này mất bao lâu?" (hỏi lại thủ tục nào), "Cảm ơn
nhé, tạm biệt.".

Câu 20 (tiền cọc), câu 5 và câu 14 có `found=false` ngay ở bước tra cứu nên bị từ chối trước khi gọi
LLM. Phạm vi voice vẫn là 15/20 và lỗi câu 20 ở lần đo giọng vẫn được giữ nguyên ở mục 2.
[`tests/test_grounding.py`](../tests/test_grounding.py) dùng LLM giả lập để thử mã mục không hợp lệ
(`"15"`, `"1"`, `"Z"`…), lời khuyên tự sinh, hết thời gian chờ, câu ngoài phạm vi và câu mơ hồ có / không
có chủ đề trước đó.

## 7. Pipeline hiện tại, bằng giọng nói

Phiên `fea8c283` (12/12/2026, 23:28–23:32), code đang nộp, cấu hình chốt (`VAD_STOP_SECS=0.2`,
`USER_IDLE_SECS=15`), micro tai nghe. Latency tính như mục 2. Ở câu 8, log thiếu TTFB của STT
nên tính từ lúc STT bắt đầu trừ 0.2 s.

| # | Câu nói | STT nghe được | Bot nói | Kết quả | Latency (s) |
| --- | --- | --- | --- | --- | ---: |
| 1 | Em thuê trọ thì cần giấy tờ gì để làm tạm trú ạ? | Đúng nguyên văn | Mục hồ sơ tạm trú (CT01 + hợp đồng) | Đúng | 3.1 |
| 2 | Nhà đi thuê có được đăng ký thường trú luôn không? | Đúng nguyên văn | Mục thường trú nhà thuê | Đúng | 3.0 |
| 3 | Có khách đến ngủ lại sau 11 giờ đêm thì báo lưu trú lúc nào? | Đúng nguyên văn | Mục thông báo lưu trú | Đúng | 3.0 |
| 4 | Đi làm xa bao lâu thì phải khai báo tạm vắng? | Đúng nguyên văn | Mục khai báo tạm vắng | Đúng | 3.0 |
| 5 | Mình muốn đổi giấy phép lái xe thì đến đâu? | "…thì **đi** đến đâu?" | "Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về tạm trú hoặc thường trú." | Từ chối đúng (`found=false`) | 1.9 |
| 6 | Chủ nhà tăng tiền thuê giữa hợp đồng thì mình có quyền đòi lại tiền cọc không? | Đúng nguyên văn | Câu từ chối chuẩn | Từ chối đúng, không còn lời khuyên tự sinh | 1.9 |
| 7 | Cái đó làm thế nào? | "**Ta** đó làm thế nào?" | Câu từ chối chuẩn | **Chưa đạt**: mong đợi hỏi lại. STT nghe sai chữ "Cái" nên không khớp mẫu câu mơ hồ | 1.7 |
| 8 | Không đăng ký tạm trú thì bị phạt bao nhiêu? | Đúng nguyên văn | Mục mức phạt, bị ngắt giữa chừng | Đúng, `interrupted=true` | 3.9 |
| 9 | Khoan, cho mình hỏi lệ phí đăng ký tạm trú thôi. | "Quan. Cho mình hỏi lệ phí đăng ký tạm trú thôi." | Mục lệ phí tạm trú | Đúng | 2.5 |
| 10 | (im lặng) | — | 15.0 s sau: "Bạn còn câu hỏi nào không?"; thêm 15.0 s: câu chào kết thúc | Đúng, `EndFrame` đóng pipeline lúc 23:32:15 | — |

Một phiên ngắn trước đó (`1031d1da`) chỉ có câu 1: STT nghe thành "Em **kê cho chị** cần giấy tờ gì
để làm **tạp chú** ạ?" nhưng bot vẫn đọc đúng mục hồ sơ tạm trú.

**So với pipeline cũ** (cùng 5 câu tuning, VAD 0.2 s): latency trung bình 2.8 s so với 4.4 s (tính
từ lượt cuối) hay 6.7 s (tính đủ lượt tạp âm); đúng 5/5 ở cả hai. Câu tiền cọc chuyển từ trả lời
ngoài tài liệu sang từ chối. Còn một lỗi: câu mơ hồ bị STT nghe sai thì bot từ chối thay vì hỏi lại.
Đề xuất: coi câu ngắn không có thuật ngữ cư trú nào mà kết thúc bằng "làm thế nào / mất bao lâu / ở
đâu" là câu mơ hồ, thay vì dựa vào chữ "cái / thủ tục" ở đầu câu.
