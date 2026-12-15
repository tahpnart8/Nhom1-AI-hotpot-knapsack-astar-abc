# 06. Dành cho leader và người đồng duyệt

Người duyệt: Phát (`tahpnart8`), và Hải Long (`Contest451`) đồng duyệt `hotpot/`, `experiments/`, `app.py`, `app_ui/`, `tests/`, `docs/`. File luật chơi và `tests/fixtures/` chỉ Phát duyệt. PR code của Phát thì Hải Long duyệt. **AI đề xuất, bạn quyết định** (R10).

## Duyệt và merge

`/hotpot-review-pr <N>`: lấy PR về nhánh tạm, rebase lên `origin/main`, chạy `ruff` và `pytest` trên cây đó, đối chiếu tiêu chí, kiểm trung thành với `docs/01` và bản JS, hàng rào file, contributor. Ra `READY`, `CHANGES NEEDED` hoặc `BLOCKED`. Đọc thêm bằng mắt: dòng `Deviation:`, cross-check có thật không, số 295 / 1.089 có từ test chạy thật không, có thư viện làm hộ thuật toán không.

Yêu cầu sửa: "Viết bình luận review tiếng Việt cho PR #<N> từ các phát hiện blocking và major: file và dòng, vấn đề, cách sửa. Không nêu tên công cụ AI. Cho tôi xem trước."

Merge khi bạn đã quyết: "Xác nhận build và policy xanh, không xung đột, rồi `gh pr merge <N> --rebase`, không `--delete-branch`. Sau đó đọc git log của main: đúng khuôn, đúng tác giả, không Co-authored-by." Không dùng squash: rebase merge giữ từng commit đứng tên người viết, là bằng chứng cho cột **C-Task distribution**.

## Giao việc

```
Đọc workflow/plan/README.md, so-huu.md và gh issue list. Đề xuất 3 issue tiếp theo có phụ thuộc đã vào main, mỗi issue một module, tiêu chí kiểm được bằng lệnh, file thuộc module đó. Chưa tạo.
```

Issue code có mã việc (`Plan item: P3-B1`), nhãn `module:`, danh sách file, tên hàm từ `docs/05`. Giao đều để **mỗi người tự commit phần của mình**; không ai code hộ ai, AI không đứng tên. Chốt tham số mặc định trước khi chạy KB1 đến KB3 (P8).

## Định kỳ

```
Kiểm sức khỏe repo, không sửa gì:
1) gh api repos/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc/contributors: chỉ 5 login trong .github/team.txt.
2) sh workflow/scripts/apply-github-settings.sh --show: ruleset, kiểu merge, giới hạn tương tác còn hạn không.
3) git shortlog -sn origin/main: ai chưa có hoặc có quá ít commit.
4) gh pr list, gh issue list: PR treo, issue blocked.
5) /hotpot-doc-check.
```

Thành viên báo "AI làm mất code": "Tìm file, hàm bị xóa hoặc đổi tên trong PR #<N> (git diff origin/main...pr-<N> --diff-filter=DR, git log --diff-filter=D --stat), so với issue; nói cái gì mất, do commit nào, phục hồi thế nào. Chưa sửa."
