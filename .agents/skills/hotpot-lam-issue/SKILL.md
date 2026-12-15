---
name: hotpot-lam-issue
description: Bắt đầu và làm một issue của đồ án lẩu (A*, ABC, bài cái túi); đọc issue, tạo nhánh đúng tên, lập kế hoạch ngắn, viết code Python bám docs và code tham chiếu, có test, giữ thực nghiệm tái lập, giữ app thống nhất. Dùng khi được bảo làm, nhận hay bắt đầu một issue số N, và trong suốt lúc code.
model: claude-sonnet-5-5
---

Làm issue `N` theo đúng `AGENTS.md`. Trả lời người dùng bằng tiếng Việt.

## A. Bắt đầu

1. Đọc issue: `gh issue view N`. Dừng nếu issue đã đóng hoặc giao cho người khác.
2. Đọc đúng phần issue chỉ ra: mục `docs/` liên quan, hàm JavaScript tương ứng trong `reference/demo_chot_mon_lau.html` nếu là việc port, và `workflow/plan/README.md` (mã việc, phụ thuộc, file mình sở hữu). Không đọc lan man.
3. Kiểm phụ thuộc: việc ở ô "Phụ thuộc" phải đã có trên `origin/main` (thân hàm không còn `NotImplementedError`). Chưa có thì dừng, báo người dùng gắn nhãn `blocked`.
4. `git status` phải sạch. Rồi `git fetch origin` và `git switch -c <type>/N-<mo-ta> origin/main` (type: `feat` cho tính năng, `fix` cho lỗi, `chore`/`docs` cho việc khác; mô tả 2–6 từ thường nối bằng `-`).
5. Nếu `git config core.hooksPath` chưa là `.githooks`: nhắc người dùng chạy `workflow\scripts\setup-dev.ps1` (Windows) hoặc `sh workflow/scripts/setup-dev.sh`.
6. **Nêu kế hoạch ngắn rồi chờ người dùng duyệt**: chép nguyên danh sách file issue cho sửa, các bước, test chứng minh từng bước, giá trị mốc sẽ kiểm (295, 1.089, khớp PuLP). Cần đổi công thức, tham số mặc định, chữ ký hàm hay thêm thư viện thì hỏi ngay ở đây.

## B. Viết code

- **Bám tài liệu**: công thức chép từ `docs/01`; logic theo hàm JS tương ứng (cùng thứ tự vòng lặp, cách phá hoà, điều kiện dừng); chữ ký và khoá kết quả (`levels`, `value`, `status`, `time_s`...) đúng `docs/05` mục 4. Chỉ viết thân hàm đã có.
- **Tự cài đặt**: thuật toán chỉ dùng `heapq`, `bisect`, `random`, `time`, numpy. Không thư viện làm thay việc tìm kiếm.
- **Dễ đọc**: hàm nhỏ làm một việc (khoảng 40 dòng); type hint ở hàm công khai; tên tiếng Anh đủ nghĩa, riêng ký hiệu của tài liệu (`P`, `D`, `V`, `T`, `c`, `g`, `v`, `SN`, `MCN`, `r`) giữ nguyên; comment tiếng Việt 1–2 dòng nói **vì sao** (ví dụ `# công thức (2.2), docs/03 mục 3`); không code chết, không biến toàn cục.
- **Test cùng lúc**: so giá trị bằng `pytest.approx(..., abs=1e-6)`; mọi nghiệm qua `check_feasible`; thuật toán ngẫu nhiên có test cùng seed cùng kết quả; test chạy nhanh.
- **Commit từng bước nhỏ** mà `pytest -q` vẫn qua, subject `type(scope): tóm tắt`: mỗi hàm (hoặc mỗi phần nhỏ) kèm test của nó là một commit, một issue thường 4 đến 10 commit. Mỗi commit của thành viên đều được giữ và tính công (rebase merge), nên **không gộp, không squash, không amend dồn** nhiều bước vào một commit. Commit đứng tên chính người dùng (git config của máy họ). **Không bao giờ** thêm `Co-authored-by` hay dòng ghi công AI.

## C. Nếu là việc thực nghiệm (`experiments/`)

- Chỉ import thuật toán từ `hotpot/`; thấy lỗi thuật toán thì báo chủ module, không vá ở đây.
- Mọi bộ dữ liệu sinh từ seed theo `docs/06` mục 3; tham số theo `experiments/configs/scenarios.yaml`, bị khoá từ khi chạy KB1.
- Chạy `--pilot` trước. `run.py` ghi nối tiếp `results/results.csv` đúng cột `docs/08` mục 9, bỏ qua khoá đã chạy, gọi `check_feasible` trước khi ghi, lưu `code_version`.
- Bảng và hình chỉ sinh từ `experiments/analysis.ipynb`. Báo ABC bằng tốt nhất / trung bình / độ lệch / tệ nhất qua 30 seed. Nói "hơn" phải kèm kiểm định (Wilcoxon, Mann–Whitney, Friedman theo `docs/08` mục 8).

## D. Nếu là việc app (`app.py`, `app_ui/`)

- Mỗi khối một file `app_ui/<khoi>.py` với hàm `render(...)`; chỉ sửa khối của mình.
- Không tính tiền, gam, điểm, cận trong giao diện; mọi số lấy từ `hotpot/`. Lời giải bọc `@st.cache_data`.
- Trạng thái chỉ trong `st.session_state` (khoá theo `docs/07` mục 5). Chữ và thông điệp đúng `docs/07`, `docs/04` mục 1. Số định dạng Việt Nam qua một hàm dùng chung.

## E. Khi GitHub báo xung đột với `main`

`git branch backup/<nhanh>` → `git fetch origin` → `git rebase origin/main`. Giữ thay đổi của **cả hai bên**; hai bên mâu thuẫn thì `git rebase --abort` và hỏi người dùng. Xong chạy lại test, rồi `git push --force-with-lease origin <nhanh>` (chỉ nhánh của mình). Không bao giờ `git merge origin/main`.

## Xong thì

Báo bằng tiếng Việt: đã làm gì, lệnh kiểm tra và kết quả thật, điều chưa kiểm chứng. Rồi dùng skill `hotpot-mo-pr`.
