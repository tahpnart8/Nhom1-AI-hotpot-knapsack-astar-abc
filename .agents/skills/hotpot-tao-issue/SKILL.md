---
name: hotpot-tao-issue
description: Leader biến một việc của đồ án lẩu thành issue GitHub tiếng Việt, có mã việc kế hoạch, module, danh sách file và tiêu chí nghiệm thu kiểm được, chia đều cho cả nhóm. Dùng khi leader muốn tạo, giao hay lên kế hoạch việc, trước khi ai code.
model: claude-sonnet-5-5
---

Tạo issue mà người khác (hoặc AI của họ) nhận là làm được ngay, không phải hỏi lại. Không viết code.

## Các bước

1. Việc chưa rõ thì hỏi tối đa 3 câu ngắn.
2. Tìm trùng: `gh issue list --state open --search "<từ khoá>"`.
3. Lấy **mã việc** và **module** trong `workflow/plan/README.md`. Không bịa mã. Việc nằm trong "Ngoài phạm vi" của `docs/00` mục 7 thì không tạo.
4. Viết thân issue theo các ô của `.github/ISSUE_TEMPLATE/viec.yml`, mỗi ô là tiêu đề cấp 3 (`### Bối cảnh`):
   - **Bối cảnh**: 3–5 dòng cho người mới, nêu file cần đọc trước.
   - **Mã việc và module**: ví dụ `P3-B1`, module B (Long). Giữ thêm dòng `Plan item: P3-B1`.
   - **Làm gì**: kết quả sau issue này.
   - **Tiêu chí nghiệm thu**: danh sách kiểm được bằng lệnh hoặc nhìn app; việc thuật toán ghi giá trị phải ra (295, 1.089, khớp PuLP trên N bài); luôn có "`pytest -q` qua, `ruff check .` sạch".
   - **File được sửa**: đường dẫn đầy đủ, đánh dấu [tạo] hoặc [sửa], đều thuộc module đó.
   - **Phụ thuộc**: mã việc phải xong trước, hoặc "không có".
5. Cỡ việc: một module, nửa ngày đến một ngày, một PR. Lớn hơn thì tách. Giữ tải 5 người đều nhau (barem chấm chia việc).
6. Viết thân ra file trong `local/`, cho leader xem nếu leader muốn, rồi:
   `gh issue create --title "<câu mệnh lệnh tiếng Việt>" --body-file <file> --label "type:<feature|bug|chore|docs>" --label "module:<a-e>" --assignee <login chủ module>`
7. Ghi số issue vào cột Issue của `workflow/plan/README.md`. Báo link issue.

Không emoji, không ghi công AI, không bịa mã việc hay tên hàm, không viết issue bằng tiếng Anh.
