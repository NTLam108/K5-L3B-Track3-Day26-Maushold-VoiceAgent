# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: Maushold
Lớp (L3A / L3B): L3B

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Nguyễn Trọng Lâm | 2A202603817 | Trưởng nhóm | Bài nâng cao D (xử lý im lặng), CP5: đánh giá bằng giọng nói, `docs/EVALUATION.md`, `ARCHITECTURE.md` mục 5, video demo, nộp bài |
| 2 | Hoàng Xuân Lĩnh | 2A202604017 | Thành viên | CP1 + CP2: chạy baseline, knowledge base, persona, `ARCHITECTURE.md` mục 1 |
| 3 | Vũ Xuân Hiếu | 2A202603860 | Thành viên | CP3 + CP4, đánh giá tra cứu và thử nghiệm thời gian chờ VAD |

## Phần cá nhân

Mỗi thành viên tạo một mục riêng, đổi tiêu đề `HoVaTen-MSSV` thành họ tên không dấu và MSSV của
mình, rồi tự viết.

## HoangXuanLinh-2A202604017

- Phần việc đã làm:
  - CP1: cài đặt, chạy baseline, hỏi 5 câu bằng giọng nói và ghi lại vấn đề từ log, transcript.
  - CP2: viết knowledge base 20 mục về đăng ký cư trú, đổi tên, câu chào và persona của agent, sửa tạm bộ
    eval cho khớp tài liệu mới, viết mục 1 của `ARCHITECTURE.md`.
- Commit / file chính: `knowledge/faq.md`, `.env.example`, `eval/questions.json`, `ARCHITECTURE.md` mục 1,
  `TEAM.md` (các commit có tiền tố `CP2`).
- Điều học được:
  - Độ trễ không chỉ do model. Ở baseline, từ lúc ngừng nói đến lúc bot cất tiếng trung bình khoảng 6 giây
    (7 lượt); 5 lượt trong số đó phải chờ thêm 1,5 đến 2,4 giây sau khi STT đã xong, vì bộ phát hiện
    hết lượt (Smart Turn) cho rằng câu chưa nói xong.
  - STT sai thì các bước sau cũng sai. "VAD" bị nghe thành "VDA", "VAR", "VAY" nên agent không tìm được tài
    liệu, dù knowledge base có mục này.
  - Heading chứa từ người dùng hay nói giúp tìm đúng mục. Tài liệu pháp luật phải kiểm tra ngày hiệu lực, vì
    quy định cư trú đã thay đổi trong năm 2026.

## VuXuanHieu-2A202603860

- CP3 đã kiểm tra 17 câu trong phạm vi và 3 câu ngoài phạm vi. Khi tăng
  `KB_MIN_SCORE` từ 0.20 lên 0.24, kết quả tăng từ 19/20 lên 20/20 trên cùng bộ câu.
- CP4 đã chuẩn bị 5 câu cố định và 3 cấu hình VAD để đo bằng giọng nói.
- Commit CP3 `1b6b7bc` gồm `eval/questions.json` và `.env.example`.
  Phương pháp đo và cấu hình được ghi ở `ARCHITECTURE.md` mục 2, 3, 4 và 6.

- Điều học được từ CP3 và CP4: bộ tra cứu có thể đúng 20/20 nhưng bot vẫn trả lời sai nếu bỏ qua tra cứu. Cần kiểm tra cả câu cuối phát ra loa.

## NguyenTrongLam-2A202603817

- Phần việc đã làm:
  - Bài nâng cao D: bot hỏi lại khi người dùng im lặng `USER_IDLE_SECS` giây, lần hai chào và đóng phiên;
    thêm biến `.env`, validate cấu hình và 10 test mới.
  - Kiểm tra failure policy (lỗi 401 với key sai), viết `ARCHITECTURE.md` mục 5.
  - CP5: hỏi bằng giọng nói 15/20 câu eval (chưa hỏi câu 6, 8, 11, 15, 16), điền `docs/EVALUATION.md`, quay video demo, chạy `submission-check`.
- Commit / file chính: `src/voice_agent/idle.py`, `src/voice_agent/bot.py`, `src/voice_agent/config.py`,
  `tests/test_idle.py`, `.env.example`, `docs/EVALUATION.md`, `ARCHITECTURE.md` mục 5, `report/README.md`.
- Điều học được:
  - Khi thử ngắt lời, cần đối chiếu transcript với âm thanh vì tạp âm cũng có thể tạo cờ `interrupted=true`.
