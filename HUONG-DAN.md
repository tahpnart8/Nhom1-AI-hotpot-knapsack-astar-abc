# Hướng dẫn làm việc (đọc 5 phút)

Một trang cho cả nhóm. Đồ án thiên về **thuật toán**: viết đúng A\* và ABC, chứng minh bằng test và thực nghiệm, giải được bài gọi món lẩu thật. Mọi thứ khác chỉ để phục vụ việc đó.

## 1. Cài một lần

```bash
git clone https://github.com/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc.git
cd Nhom1-AI-hotpot-knapsack-astar-abc
python -m venv .venv
.venv\Scripts\activate            # macOS, Linux: source .venv/bin/activate
pip install -r requirements.txt ruff
workflow\scripts\setup-dev.ps1    # macOS, Linux: sh workflow/scripts/setup-dev.sh
```

Lệnh cuối bật hook kiểm commit.

**Để commit được tính công:** `git config --global user.email` phải là một email **đã xác minh** trong <https://github.com/settings/emails> (hoặc email dạng `...@users.noreply.github.com` của bạn). Email khác thì commit vẫn lên repo nhưng **không được tính cho bạn** trên trang Contributors; CI sẽ báo đỏ để bạn sửa kịp.

**Model AI: cả nhóm dùng Claude Sonnet 5.5**, không dùng Opus.
- Claude Code: repo đã đặt sẵn mặc định (`.claude/settings.json`) và mọi skill đều chạy Sonnet 5.5. Đừng đổi bằng `/model`.
- Antigravity: chọn **Claude Sonnet 5.5** trong ô chọn model trước khi bắt đầu.

## 2. Làm một việc: 5 bước

**Bước 1. Nhận issue.** Leader giao issue cho bạn trên GitHub. Việc nào của ai: [`workflow/plan/README.md`](workflow/plan/README.md).

**Bước 2. Mở phiên AI mới, dán:**

```text
Làm issue #<N> theo skill hotpot-lam-issue. Đọc issue và đúng tài liệu nó chỉ ra,
tạo nhánh, rồi cho tôi xem kế hoạch ngắn trước khi code.
```

Claude Code: `/hotpot-lam-issue`. Antigravity: `/lam-issue`. Đọc kế hoạch, sửa nếu sai, rồi bảo AI làm.

**Bước 3. Làm từng bước nhỏ.** Mỗi bước: AI code và test, bạn đọc `git diff`, chạy:

```bash
ruff check .
pytest -q
```

Xanh thì commit. Không hiểu đoạn nào thì hỏi AI giải thích trước khi commit.

**Commit nhỏ và thường xuyên**: mỗi hàm hoặc mỗi phần nhỏ kèm test của nó là một commit, một issue thường có 4 đến 10 commit. Repo dùng rebase merge nên **mọi commit của bạn đều được giữ trên `main` và tính công**; đừng gộp chúng lại thành một (không squash, không amend dồn).

**Bước 4. Mở PR**: `/hotpot-mo-pr` (Antigravity: `/mo-pr`). AI kiểm lại và mở PR tiếng Việt có `Closes #N`.

**Bước 5. Chờ duyệt.** Phát (hoặc Long với phần code) duyệt và merge. Có góp ý thì sửa trên cùng nhánh rồi push lại.

## 3. Máy sẽ chặn, đừng cố lách

| Điều | Ai chặn |
| --- | --- |
| Commit, PR, issue có dòng `Co-authored-by` mang tên AI (Claude, Gemini, Copilot, Codex...) hay "Generated with". **Áp dụng mọi người.** | Hook `commit-msg`, CI `build` |
| Push thẳng lên `main`, tên nhánh sai dạng `type/<số issue>-<mo-ta>` | Hook `pre-push`, GitHub |
| Subject commit sai dạng `type(scope): tóm tắt` (type: feat fix docs refactor test chore build ci; viết thường, không chấm cuối) | Hook, CI |
| Commit file trong `local/`, file `.env`, khoá, file trên 5 MB | Hook `pre-commit` |
| Test hoặc ruff đỏ | CI `build` |

**Lỡ có dòng Co-authored-by**: trên nhánh của bạn, `git commit --amend` xoá dòng đó, rồi `git push --force-with-lease`.

## 4. Mấy điều nên nhớ

- **Mỗi người tự commit phần của mình**, từ máy mình. Thầy chấm cột chia việc.
- **Commit chỉ được tính khi vào `main`**: mở PR sớm, sửa góp ý nhanh để được merge. Xem công của từng người ở tab Insights > Contributors của repo.
- **Công thức lấy từ `docs/01`**, logic bám `reference/demo_chot_mon_lau.html`. Bàn 4 người phải ra **295**, bàn 10 người **1.089**.
- **Không dùng thư viện làm thay thuật toán** (simpleai, deap...): thầy chấm "cài đặt lại từ đầu".
- **Chỉ sửa file issue cho phép.** Thấy lỗi ở phần người khác thì ghi vào issue, nhắn họ.
- **Nháp để trong `local/`**: không bao giờ bị commit.
- **Mỗi issue một phiên chat mới**, phiên dài AI hay quên luật.
- **Vướng** (tài liệu mâu thuẫn, thiếu tên hàm, cần thư viện mới): bình luận trong issue, gắn nhãn `blocked`, nhắn Phát.
- **GitHub báo PR xung đột**: bảo AI "làm theo mục E của skill hotpot-lam-issue" (rebase, không merge main vào nhánh).

Luật đầy đủ cho AI: [`AGENTS.md`](AGENTS.md).
