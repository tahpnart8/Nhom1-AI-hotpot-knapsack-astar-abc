# 01. Khởi tạo

## A. Máy của bạn (một lần)

Tự đặt danh tính Git bằng email đã gắn vào GitHub (không nhờ AI), clone, rồi làm theo `AGENTS.md` mục 5: tạo `.venv`, `pip install -r requirements.txt ruff`, chạy `workflow\scripts\setup-dev.ps1` (macOS, Linux: `sh workflow/scripts/setup-dev.sh`). Kiểm nhanh:

```
Kiểm tra môi trường, KHÔNG sửa file nào. Báo kết quả thật từng lệnh:
1. git config core.hooksPath (phải ra .githooks)
2. git var GIT_AUTHOR_IDENT (tên và email của tôi, không phải tên công cụ AI)
3. sh workflow/scripts/check-contributors.sh identity
4. ruff check . và pytest -q
Lệnh nào lỗi thì chỉ tôi cách sửa. Đừng tự chạy git config user.*.
```

## B. Mở đầu phiên AI (mỗi lần mở chat mới)

```
Repo này là đồ án Python "Chốt món lẩu nhóm" (A* và ABC cho bài toán cái túi, app Streamlit). Đọc: AGENTS.md, workflow/memory/people.md, workflow/memory/preferences.md, các mục cuối của workflow/memory/decisions.md, workflow/plan/README.md, workflow/plan/so-huu.md.
Chưa sửa file nào. Trả lời ngắn:
1. Bài toán là gì (một câu); mốc kiểm tra của bàn mẫu 4 người và 10 người?
2. Ba luật bạn dễ vi phạm nhất (số P hoặc R)?
3. Việc của tôi thuộc module nào, tôi được sửa file nào?
4. Ba tên hàm hoặc khoá kết quả bạn sẽ dùng, kèm tài liệu và mục chứa từng tên. Không thấy thì nói "không có trong đặc tả".
5. Bạn chưa chắc điều gì? Không chắc thì nói, đừng đoán.
```

AI đang bịa nếu: nêu luật không có trong `AGENTS.md`, mốc khác 295 và 1.089, tên hàm không có ở `docs/05` mục 4, hoặc định dùng thư viện có sẵn cho A\* hay ABC. Bảo nó đọc lại. Chỉ hỏi một câu ngắn thì bỏ bước này được.

## C. Biến ý tưởng thành issue

Issue code thường do leader mở theo `workflow/plan/README.md`. Bạn thấy lỗi hoặc cần việc nhỏ:

```
/hotpot-new-issue Tôi muốn: <mô tả>.
Tìm issue trùng, lấy mã việc (ví dụ P3-B1) và module từ workflow/plan/, đừng bịa mã. Hỏi tối đa 3 câu, soạn theo .github/ISSUE_TEMPLATE và CHO TÔI XEM TRƯỚC. Viết TIẾNG VIỆT có dấu. Chỉ tạo khi tôi nói "tạo".
```

Kiểm bản xem trước:

- Tiêu chí nghiệm thu kiểm được bằng lệnh hoặc nhìn app (295, 1.089, trùng PuLP; `pytest -q` qua, `ruff check .` sạch).
- "File được tạo hoặc sửa" đều thuộc module của issue; có "Cấm đụng", "Ngoài phạm vi"; tên lấy từ `docs/05`.
- Một module, nửa ngày đến một ngày, một PR. Việc không có mã kế hoạch hoặc nằm trong "Ngoài phạm vi" (`docs/00` mục 7): hỏi leader.
