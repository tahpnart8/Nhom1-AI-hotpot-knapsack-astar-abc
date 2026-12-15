---
name: hotpot-review
description: Leader hoặc Long duyệt một Pull Request của đồ án lẩu so với issue của nó, chạy test trên cây đã ghép với main, đưa khuyến nghị. Dùng khi được bảo review, kiểm tra hay đánh giá PR số N. Không tự duyệt hay merge nếu không được bảo.
model: claude-sonnet-5-5
---

Câu hỏi của review: **nếu merge ngay bây giờ, `main` còn đúng không?** Chỉ đọc, không sửa file của PR.

## Các bước

1. `gh pr view N --json title,body,author,files,statusCheckRollup` và issue nó đóng. Ghi lại tiêu chí nghiệm thu và danh sách file được sửa.
2. Ghép thử: nhớ nhánh hiện tại; `git fetch origin pull/N/head:pr-N`, `git switch pr-N`, `git rebase origin/main` (chỉ trên nhánh tạm). Xung đột là một phát hiện: `git rebase --abort` và báo.
3. `ruff check .` và `pytest -q` trên nhánh tạm; ghi kết quả thật.
4. Đối chiếu từng tiêu chí nghiệm thu với code và kết quả test, không tin lời mô tả PR.
5. Đối chiếu với `AGENTS.md` mục 3: công thức đúng `docs/01`, logic khớp hàm JS trong `reference/`, cận A\* vẫn admissible và không đổi giá trị, ABC đúng (2.2) và fitness = tổng điểm, không thư viện làm thay thuật toán, có seed, tham số mặc định không đổi, có `check_feasible`.
6. Phạm vi và lịch sử: file ngoài danh sách issue, file của module khác, code bị xoá hay đổi tên, thư viện mới, file trong `local/`, commit có `Co-authored-by` mang tên AI (lỗi chặn), commit không đứng tên thành viên.
7. Quay lại nhánh cũ, xoá nhánh `pr-N`.
8. Báo bằng tiếng Việt: khuyến nghị `SẴN SÀNG`, `CẦN SỬA` hoặc `CHẶN`; các phát hiện kèm file và dòng, mức `chặn` / `nên sửa` / `nhỏ` / `câu hỏi`; lệnh đã chạy và kết quả; điều chưa kiểm được.

Chỉ merge khi leader (hoặc Long với phần code anh ấy duyệt) bảo: `gh pr merge N --rebase`.
