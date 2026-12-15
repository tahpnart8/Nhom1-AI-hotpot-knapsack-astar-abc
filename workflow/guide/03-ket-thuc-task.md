# 03. Kết thúc task

```
Code xong -> /hotpot-open-pr -> Cross-check (AI khác) -> Nhắn người duyệt -> Sửa theo góp ý -> Rebase merge
```

## 1. Trước khi mở PR

Bạn đã tự chạy `pytest -q`, và `streamlit run app.py` nếu đụng app? PR phải nói thật phần nào đã chạy.

Nhánh chỉ chậm hơn `main` thì không cần làm gì. GitHub báo xung đột mới chạy `/hotpot-sync-branch`: tạo nhánh sao lưu, **rebase** lên `origin/main` (không merge `main` vào nhánh), giữ code cả hai bên, chạy lại test, `git push --force-with-lease` lên **nhánh của bạn**. Mâu thuẫn thật thì nó dừng và hỏi bạn.

## 2. Mở PR

```
/hotpot-open-pr
Tiêu đề và mô tả bằng TIẾNG VIỆT có dấu (type, scope, Closes, Removal-Issue, Deviation giữ tiếng Anh). "Đã kiểm tra thế nào": tôi đã tự chạy <lệnh và kết quả>. Chưa chạy: <...>. Đừng ghi điều tôi chưa nói là đã chạy.
```

Skill kiểm `ruff`, `pytest`, phạm vi, file bị xóa, commit, tác giả rồi mở PR theo template (PR chỉ đổi tài liệu dùng `tai-lieu.md`). Kiểm: tiêu đề dạng `feat(astar): port A* từ bản JS, ra 295 và 1.089`; chỉ đánh dấu ô bạn thật sự đã kiểm; CI `build` và `policy` xanh, đỏ thì xem [04](04-tinh-huong.md).

## 3. Cross-check bằng AI khác

Phiên chat **mới**, nên dùng **model khác**, **chỉ cho đọc**. Trong Claude Code có sub-agent `reviewer` chỉ đọc (`CLAUDE.md`).

```
Bạn là reviewer độc lập, CHỈ ĐỌC: không sửa file, không commit, không đăng gì lên GitHub. Đọc AGENTS.md rồi review PR #<N>:
1. gh pr view <N>, gh issue view <issue được đóng>: ghi tiêu chí nghiệm thu và danh sách file.
2. gh pr diff <N>: báo file ngoài danh sách hoặc thuộc module khác (workflow/plan/so-huu.md).
3. Kiểm từng tiêu chí (bằng chứng là dòng code hay test nào); công thức theo docs/01; logic theo bản JS; cận A* không đổi; ABC theo (2.2); seed; tham số và chữ ký docs/05 mục 4 không đổi; check_feasible; không thư viện làm hộ; file bị xóa; tài liệu.
4. Nếu được: lấy PR về nhánh tạm, rebase lên origin/main, chạy ruff check . và pytest -q, báo đúng lệnh và kết quả; không chạy được thì nói "chưa chạy".
Trả lời: ổn / cần sửa / chặn, rồi vấn đề theo blocking, major, minor kèm file và dòng. Không chắc thì ghi "không chắc".
```

Vấn đề đúng thì sửa (mỗi cái một commit nhỏ, `git push`); reviewer hiểu sai thì nói lý do trên PR. Nhờ AI soạn tóm tắt cross-check bằng tiếng Việt, **không nêu tên công cụ AI, không @ ai**, rồi bạn tự đọc và đăng. Không cài bot hay GitHub App review vào repo: chúng hiện thành contributor (R8). Bỏ qua được khi PR chỉ sửa tài liệu hoặc vài dòng chữ.

## 4. Nhờ người duyệt

`CODEOWNERS` tự gọi người duyệt: Phát (`tahpnart8`) hoặc Hải Long (`Contest451`) với `hotpot/`, `experiments/`, `app.py`, `app_ui/`, `tests/`, `docs/`; chỉ Phát với `tests/fixtures/`, `requirements.txt`, `pyproject.toml`, `workflow/`, `.github/`, `.githooks/`, `.agents/`, `.claude/`, `AGENTS.md`, `CLAUDE.md`. Nhắn nhóm:

```
PR #<N> <tiêu đề>: <làm được gì>. CI xanh. Đã cross-check. Đã tự chạy: <pytest, app, thực nghiệm>. Cần xem kỹ: <chỗ rủi ro hoặc chưa chắc>.
```

Không ai tự merge PR của mình.

## 5. Khi người duyệt góp ý

```
Đọc góp ý ở PR #<N> (gh pr view <N> --comments). Với mỗi góp ý: hiểu là gì, đồng ý không và vì sao, sẽ sửa thế nào. CHƯA SỬA, chờ tôi xác nhận.
```

Sau khi xác nhận: mỗi góp ý một commit nhỏ trên cùng nhánh, không tạo PR mới, không merge `main` vào nhánh; `ruff check .`, `pytest -q`, `git push`. Không đồng ý thì trả lời bằng lý do kỹ thuật cụ thể.

## 6. Sau khi merge

```
git switch main
git pull
git branch -d <nhánh của bạn>
```

Xóa cả nhánh sao lưu nếu có. Issue tự đóng nhờ `Closes #<N>`. Điều đáng nhớ: lựa chọn giữa các phương án ghi bằng `/hotpot-record-decision`; bẫy của thư viện ghi vào `workflow/memory/code/`.
