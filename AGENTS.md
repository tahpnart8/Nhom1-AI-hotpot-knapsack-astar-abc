# AGENTS.md – Luật cho mọi công cụ AI trong repo này

Claude Code, Antigravity, Codex... đều đọc file này (`CLAUDE.md` import nó). Người không bị ràng buộc bởi file này; nó tồn tại vì AI sửa nhanh nhiều file và có thể báo làm điều nó chưa làm. Cách người dùng làm việc: [`HUONG-DAN.md`](HUONG-DAN.md).

## 1. Đồ án

Đồ án môn **Trí tuệ nhân tạo** (UEH, Nhóm 1, 5 người): *A\* và Artificial Bee Colony (ABC) cho bài toán cái túi*, bài thực tế **"Chốt món lẩu nhóm"**, app demo Streamlit.

Một bàn 4 đến 10 người (thực nghiệm tới 20) bình chọn món (0 / Thích 1 / Rất thích 2). Chọn **mỗi món gọi mấy phần** (0; 0,5; 1; 1,5...) để tổng điểm thích lớn nhất, với tổng tiền (gồm nồi) ≤ ngân sách và tổng gam ≤ sức ăn cả bàn. Đây là bounded knapsack 2 ràng buộc, lợi ích giảm dần; mỗi món là một biến nguyên s = số nửa phần.

**Đồ án thiên về thuật toán.** Thứ được chấm (`workflow/plan/barem.md`): thuật toán **tự cài đặt từ đầu**, thực nghiệm chứng minh và so sánh, app giải bài thực tế, báo cáo, và **chia việc đều** trong nhóm. Việc không phục vụ những thứ này thì không làm.

## 2. Đọc gì

| Khi làm | Đọc |
| --- | --- |
| Bối cảnh, phạm vi, "Ngoài phạm vi" | `docs/00-tong-quan.md` |
| Mọi công thức tiền, gam, điểm | `docs/01-mo-hinh-toan.md` (**nguồn sự thật**) |
| A\* · ABC · chế độ giải, PuLP, tham lam | `docs/02` · `docs/03` · `docs/04` |
| Cấu trúc code, **chữ ký hàm**, dữ liệu, test | `docs/05-kien-truc-code.md` |
| Dữ liệu · app · thực nghiệm · lộ trình | `docs/06` · `docs/07` · `docs/08` · `docs/09` |
| Lý do thiết kế, câu hỏi bảo vệ, nguồn | `docs/10` · tài liệu của thầy: `docs/11` |
| **Chi tiết đã chốt (thắng mọi tài liệu khác khi khác nhau)** | `docs/12-chot-chi-tiet.md` |
| Ai làm việc gì, sở hữu file nào | `workflow/plan/README.md` |

Code tham chiếu đã kiểm chứng: `reference/demo_chot_mon_lau.html`. Khi port sang Python, **bám đúng logic file này**. Kết quả chuẩn: `tests/fixtures/expected_demo.json`.

## 3. Quy tắc bất biến của mô hình và thuật toán

1. **Một mô hình duy nhất** (`docs/01`): Tiền(s) = ⌊s/2⌋·giá + (s lẻ ? giá_nửa : 0), món không có nửa phần thì s·giá. Gam(s) = q·g với q = s/2 (có nửa phần) hoặc s. Điểm(s) = V·u(q), V = tổng bình chọn × 10; đĩa nguyên thứ k được r^(k−1), nửa đĩa được nửa giá trị đĩa đang dở, r = 0,6. Giá nửa phần = round(0,55·giá/1000)·1000. Sức ăn ít 300 / vừa 450 / nhiều 600 g.
2. **Thuật toán chỉ nằm trong `hotpot/`**. App và thực nghiệm chỉ `import`. `hotpot/` không import `streamlit`, không `print`.
3. **Tự cài đặt từ đầu**: A\*, ABC, repair, tham lam chỉ dùng thư viện chuẩn và numpy. PuLP chỉ ở `hotpot/reference.py` làm thước đo OPT.
4. **A\* giữ heuristic admissible**: UB = min(cận theo gam, cận theo tiền với bước rẻ nhất). Mọi tối ưu tốc độ phải cho đúng cùng giá trị cận.
5. **ABC dùng công thức (2.2)** v = s + φ(s − s_k), rồi làm tròn và kẹp; mọi nghiệm được repair cho hợp lệ; fitness = tổng điểm.
6. **Không đặt file `abc.py`** (che module chuẩn `abc`). Dùng `abc_colony.py`.
7. **Tiền là `int`**; so sánh ràng buộc với dung sai `1e-9`.
8. **Mọi thứ ngẫu nhiên có seed**; thực nghiệm phải tái lập được.
9. **Tham số mặc định bị khoá** (SN 20, limit 40, MCN 150, r 0,6) từ khi chạy KB1–KB3. Đổi thì chạy lại toàn bộ.
10. **Mọi nghiệm qua `check_feasible()`** trước khi ghi kết quả.
11. **Tên app là "AnhHaiđilẫu"** (tên chơi chữ, leader chốt 2026-12-15, đồ án học tập). Không dùng logo, hình ảnh, khẩu hiệu hay font riêng của quán thật; mọi hình trong app do nhóm tự vẽ. Báo cáo gọi chế độ ABC → A\* là "thiết kế của nhóm".
12. **Mốc kiểm tra**: bàn mẫu 4 người = **295**, 10 người = **1.089** (r = 0,6). Test so giá trị, không so danh sách món.

## 4. Luật làm việc

1. **Nói đúng cái đã chạy.** Ghi lệnh và kết quả thật. Chưa chạy thì nói chưa chạy. Không bịa hàm, tham số của thư viện; chưa kiểm được thì ghi "chưa kiểm chứng".
2. **Ở trong issue.** Chỉ sửa file issue liệt kê và module mình sở hữu (`workflow/plan/README.md` mục 4). Không refactor dạo, không đổi tên, không xoá code của người khác.
3. **Tên và chữ ký hàm lấy từ `docs/05`.** Giai đoạn 0 đã tạo sẵn mọi hàm công khai; chỉ viết thân. Thiếu tên cần dùng, hoặc `docs/` mâu thuẫn với code tham chiếu: **dừng và hỏi trong issue**, không tự chọn.
4. **Hỏi trước** khi đổi công thức, tham số mặc định, chữ ký hàm, schema dữ liệu, hay thêm thư viện vào `requirements.txt`.
5. **Có test.** Code thuật toán hay công thức đi kèm test pytest nhỏ nhất bắt được lỗi. Trước khi xong: `ruff check .` và `pytest -q`.
6. **Không ghi công AI, không bao giờ.** Không dòng `Co-authored-by` mang tên Claude hay bất kỳ agent nào, không "Generated with", không tên công cụ AI làm tác giả, trong commit, PR, issue. Áp dụng mọi thành viên. Không chạy `git config user.name/email`. Hook và CI chặn; không tìm cách lách.
7. **Git:** nhánh `type/<số issue>-<mô-tả>` từ `main` mới nhất; commit `type(scope): tóm tắt` (type: feat fix docs refactor test chore build ci; viết thường, không chấm cuối). Không push lên `main`, không `--force` lên `main`, không `--no-verify`, không merge `main` vào nhánh (cần bắt kịp thì rebase). Một issue một PR, rebase merge. AI không tự merge; leader bảo merge thì `gh pr merge N --rebase`.
8. **Không commit gì trong `local/`**, không commit khoá, token, `.env`.

## 5. Ngôn ngữ

Mọi thứ người đọc (issue, PR, tài liệu, comment và docstring trong code, chữ trong app, câu trả lời) viết **tiếng Việt có dấu**. Tên biến, hàm: tiếng Anh không dấu. Số trong app kiểu Việt Nam: `1.089`, `2,5`, `2.988.000 đ`. Không emoji.

## 6. Skill

| Skill | Dùng khi |
| --- | --- |
| `hotpot-tao-issue` | Leader biến một việc thành issue |
| `hotpot-lam-issue` | Thành viên bắt đầu và làm một issue (code, thực nghiệm, app) |
| `hotpot-mo-pr` | Làm xong, kiểm tra rồi mở PR |
| `hotpot-review` | Leader hoặc Long duyệt PR |

Mọi skill chạy bằng **Claude Sonnet 5.5** (`model: claude-sonnet-5-5` trong frontmatter; `.claude/settings.json` cũng đặt mặc định này). Cả nhóm dùng Sonnet 5.5, không dùng Opus.

Nguồn skill ở `.agents/skills/` (Antigravity), bản sao ở `.claude/skills/` (Claude Code). Sửa ở `.agents/skills/` rồi chạy `sh workflow/scripts/sync-ai-skills.sh`.
