# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nhóm Maushold (thành viên trong [`TEAM.md`](../TEAM.md))
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Thủ tục đăng ký cư trú (tạm trú, thường trú, lưu trú, tạm vắng)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1IlBjUSJXWblRcFcPfVpcplo3wwRt5XXf/view?usp=sharing

Thư mục nhóm: https://drive.google.com/drive/folders/19JTUIpPobnX2oAV6IlHDmnbpx4xYBnel?usp=sharing

Trong video (phiên `5719d671`): câu hỏi giấy tờ tạm trú được trả lời đúng tài liệu, câu "giá vàng hôm
nay" bị từ chối, bot đang đọc mức phạt thì bị ngắt lời và chuyển sang trả lời lệ phí. Video kết thúc trước phần thử im lặng.
Số liệu bài D do nhóm ghi riêng trong [báo cáo đánh giá](../docs/EVALUATION.md).

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus) | Lâm: viết code và test bài nâng cao D (`idle.py`, `bot.py`, `config.py`, `tests/test_idle.py`), khung `docs/EVALUATION.md`, `ARCHITECTURE.md` mục 5, kịch bản hỏi thử. Số liệu và transcript do nhóm tự đo. |
| Claude Code (Claude Opus) | Lĩnh: cài đặt môi trường, hỗ trợ tra cứu nguồn và soạn `knowledge/faq.md`, persona trong `.env.example`, bộ eval tạm ở CP2, `ARCHITECTURE.md` mục 1; hướng dẫn phân tích log, transcript CP1 và soạn nháp mục cá nhân trong `TEAM.md`. Lĩnh tự chạy agent và hỏi bằng giọng nói để lấy số liệu CP1. Lĩnh check và update lại các nội dung do AI tạo ra|
| OpenAI Codex | Hiếu dùng để viết câu hỏi CP3, chạy eval, so sánh ngưỡng, chuẩn bị bảng CP4, sửa cơ chế tra cứu, bổ sung test, CI và rà soát tài liệu. |
