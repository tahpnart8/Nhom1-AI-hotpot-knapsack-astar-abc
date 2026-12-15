# 05. Khi nào được phá lệ

Bạn chịu trách nhiệm về **kết quả** (code đúng, đọc được, không phá thứ của người khác), không phải về việc làm đủ mọi bước.

## Bỏ qua thoải mái khi hợp lý

- Prompt mở đầu phiên: khi chỉ hỏi một câu.
- Explore và Plan riêng, nhiều commit, AI tự review, cross-check: khi việc nhỏ (dưới khoảng 30 dòng, chỉ tài liệu hay chữ).
- `local/steps-<N>.md`: khi phiên ngắn.
- Prompt mẫu và lệnh gạch chéo: luôn được viết theo cách của bạn, miễn giữ ý chính (AI cho thấy nó hiểu, bạn duyệt, từng bước, có bằng chứng).

## Nên giữ, và lý do

Không máy nào ép, nên phá thì thường chỉ mình bạn thấy hậu quả, cho tới lúc chấm điểm.

| Nên giữ | Vì sao |
| --- | --- |
| Đọc `git diff` trước khi commit; ghi đúng lệnh và kết quả trong PR | Commit mang tên bạn; cả nhóm dựa vào đó |
| Tự chạy `streamlit run app.py` khi đụng app | AI không thấy màn hình |
| Công thức từ `docs/01`, logic theo bản JS, tên hàm từ `docs/05` | Ba phần (thuật toán, thực nghiệm, app) phải ghép được |
| A\*, ABC tự cài, không thư viện làm hộ | Thầy chấm "cài đặt lại từ đầu" |
| Không sửa 295, 1.089 hay `expected_demo.json` cho khớp code | Mốc đã kiểm chứng; lệch là code sai (P12) |
| Seed cho mọi ngẫu nhiên; không đổi tham số mặc định sau khi chạy KB1 đến KB3; không đặt `abc.py` | P7, P8, P5 |
| Hỏi leader trước khi đổi công thức, tham số, chữ ký, thêm thư viện, xóa tính năng | R6: thiệt hại lan sang bốn người còn lại |
| Chỉ sửa file trong issue và thuộc module mình; không làm việc "Ngoài phạm vi" | `so-huu.md`, `docs/00` mục 7 |
| Tự commit phần của mình | Cột C-Task distribution chấm theo commit đứng tên ai |
| Chỉ thêm, không sửa dòng cũ trong `decisions.md` | Sổ quyết định là lịch sử |

## Máy sẽ chặn; đừng cố lách

| Ranh giới | Ai chặn |
| --- | --- |
| **Không dòng `Co-authored-by` mang tên agent** (Claude, Gemini, Copilot, Codex...), không "Generated with", không tên công cụ AI trong commit, PR, issue. Mọi thành viên, không ngoại lệ. Lỡ có: `git commit --amend` trên nhánh của bạn rồi `git push --force-with-lease` nhánh đó ([04](04-tinh-huong.md)) | Hook `commit-msg`, CI `policy` |
| Tác giả commit là tài khoản trong `.github/team.txt`, danh tính không giống công cụ AI | Hook, CI |
| Không đẩy lên `main`, không force push `main`, không `--no-verify` | Hook `pre-push`, ruleset |
| Không merge `main` vào nhánh; bắt kịp bằng rebase | CI (PR được rebase merge) |
| Không commit `local/`, `.env`, khóa, file trên 5 MB | Hook `pre-commit` |
| Tên nhánh, subject, tiêu đề PR theo `.github/NAMING.md`; PR có `Closes #N`, viết tiếng Việt có dấu | Hook, CI |
| Xóa hoặc đổi tên file ở `hotpot/`, `experiments/`, `app_ui/`, `app.py` cần `Removal-Issue: #N` | CI |
| `requirements.txt`, `pyproject.toml` chỉ đổi trong PR `build(...)` hoặc `chore(...)` | CI |
| `ruff check .` và `pytest -q` xanh | CI `build` |

Ranh giới nào cản một việc hợp lý: đừng lách, nhắn leader.

## Cách phá lệ đúng

1. Hiểu vì sao bước đó tồn tại (bảng trên).
2. Vẫn thấy hợp lý thì phá, và ghi một dòng trong "Tóm tắt" của PR: `Deviation: bỏ cross-check vì PR chỉ sửa 8 dòng chữ hiển thị trong app_ui/table.py.` Không phải đơn xin phép; nó giúp người duyệt biết đọc ở đâu.
3. Phá cùng một chỗ nhiều lần: mở issue `chore` đề xuất sửa guide hoặc `AGENTS.md` (chỉ leader sửa).

AI từ chối một bước ở "Nên giữ" mà bạn phá có chủ đích thì nói thẳng: "Tôi biết luật <số> yêu cầu <điều đó>. Lần này bỏ qua vì <lý do>. Chỉ làm <phạm vi hẹp>, ghi lại để tôi đưa vào dòng Deviation." Không áp dụng cho "Máy sẽ chặn": AI sẽ không thêm dòng đồng tác giả hay đẩy lên `main`, kể cả khi bạn bảo.

Guide cũng có thể sai: prompt nào tệ, bước nào thừa, nói với leader.
