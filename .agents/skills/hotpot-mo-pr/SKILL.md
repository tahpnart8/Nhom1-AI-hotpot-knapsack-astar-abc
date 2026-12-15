---
name: hotpot-mo-pr
description: Kiểm tra việc đã làm xong rồi mở Pull Request tiếng Việt cho một issue của đồ án lẩu, không có dòng ghi công AI. Dùng khi code xong và người dùng muốn mở, tạo hay nộp PR.
model: claude-sonnet-5-5
---

Mở đúng một PR cho nhánh hiện tại. Kiểm trước, mở sau cùng.

## Các bước

1. Nhánh phải dạng `type/N-mo-ta`; đọc lại issue N (`gh issue view N`).
2. `ruff check .` và `pytest -q`. Giữ kết quả thật. Đỏ thì sửa hoặc báo, không mở PR khi test đỏ trừ khi người dùng bảo.
3. **Phạm vi**: `git diff --name-only origin/main...HEAD` chỉ gồm file issue cho sửa, không file nào trong `local/`. Có file ngoài danh sách thì bỏ ra hoặc hỏi.
4. **Không mất code**: `git diff --diff-filter=DR --name-status origin/main...HEAD` không được xoá hay đổi tên file trong `hotpot/`, `experiments/`, `app_ui/`, `app.py` nếu leader chưa đồng ý trong issue.
5. **Việc thuật toán**: giá trị mốc của issue (295, 1.089, khớp PuLP) phải do test sinh ra; tham số mặc định và chữ ký hàm không đổi.
6. **Commit**: `git log --format='%h %an <%ae> %s' origin/main..HEAD` phải đứng tên người dùng, với email gắn tài khoản GitHub của họ (không thì CI báo đỏ và commit không được tính công). Giữ nguyên các commit nhỏ, không gộp lại. `git log --format=%B origin/main..HEAD` không có dòng `Co-authored-by` mang tên AI hay dòng "Generated with". Có thì dừng, báo người dùng sửa bằng `git commit --amend` (hoặc rebase lại commit đó) trên nhánh của mình rồi `git push --force-with-lease`.
7. Push: `git push -u origin HEAD`. Viết nội dung PR ra file trong `local/` theo `.github/PULL_REQUEST_TEMPLATE.md`, rồi `gh pr create --title "<tiêu đề>" --body-file <file>`.
   - Tiêu đề: `type(scope): tóm tắt tiếng Việt`, viết thường, không chấm cuối, ví dụ `feat(astar): port A* từ bản JS, ra 295 và 1.089`.
   - Thân có `Closes #N`, phần "Đã kiểm tra" dán lệnh và kết quả thật của bước 2, ảnh chụp nếu sửa app.
8. Báo bằng tiếng Việt: link PR, kết quả kiểm tra, việc chưa kiểm được. Không tự merge.
