# Bản đồ sở hữu

Ai được sửa file nào. Mỗi file có đúng một chủ. Issue chỉ liệt kê file của module nó thuộc về; file của người khác chỉ được gọi, không được sửa (AGENTS.md R18, R19).

> **Trạng thái: BẢN ĐỀ XUẤT (2026-12-15).** Leader chốt cùng `README.md` trước khi mở issue.

## 1. Năm module

| Module | Chủ | GitHub |
| --- | --- | --- |
| A. Mô hình và dữ liệu | Nguyễn Thùy Ngân | `loopy-tnw` |
| B. A\* và chế độ giải | Nguyễn Lê Hải Long | `Contest451` |
| C. ABC và tham lam | Nguyễn Hoàng Phúc | `PmSubin` |
| D. App Streamlit | Trần Anh Tú | `tranannhtu21012006` |
| E. Thực nghiệm và nền móng | Trần Đức Phát | `tahpnart8` |

## 2. File theo module

| File | Module |
| --- | --- |
| `hotpot/data.py`, `hotpot/model.py`, `hotpot/reference.py` | A |
| `tests/test_model.py`, `tests/test_reference.py` | A |
| `data/menu.csv` (menu thật) | A |
| `app_ui/encoding.py` (khối 6), `app_ui/model_info.py` (khối 9) | A |
| `hotpot/astar.py`, `hotpot/solver.py` | B |
| `tests/test_astar.py`, `tests/test_solver.py` | B |
| `app_ui/internals.py` (khối 7) | B |
| `hotpot/greedy.py`, `hotpot/abc_colony.py` | C |
| `hotpot/whatif.py` (lý do chưa gọi, đường cong ngân sách; tên hàm leader thêm vào `docs/05` trước P5-C1) | C |
| `tests/test_greedy.py`, `tests/test_abc.py`, `tests/test_whatif.py` | C |
| `app_ui/whatif.py` (khối 8 và mục "Được thích nhưng chưa gọi") | C |
| `app.py` (ghép các khối), `app_ui/state.py`, `app_ui/format.py` | D |
| `app_ui/table.py` (khối 1), `app_ui/budget_pot.py` (khối 2), `app_ui/mode.py` (khối 3), `app_ui/menu_vote.py` (khối 4), `app_ui/order.py` (khối 5) | D |
| `experiments/` toàn bộ, `results/`, `reports/`, `data/instances/`, `data/opt.csv` | E |
| `tests/test_smoke.py`, `tests/test_experiments.py` | E |

## 3. Cách các khối app gặp nhau

- `app.py` (Tú) gọi mỗi khối bằng một hàm `render(...)` của file khối đó. Chữ ký `render` của từng khối do Tú tạo sẵn ở P7-D1 (thân ném `NotImplementedError` hoặc hiện "Đang làm"), chủ khối chỉ điền thân.
- Trạng thái chung chỉ nằm trong `st.session_state`, khoá theo `docs/07-app-streamlit.md` mục 5, đọc ghi qua `app_ui/state.py`. Khối nào cần khoá mới thì xin Tú trong issue.
- Định dạng số kiểu Việt Nam (`2.988.000 đ`, `2,5 phần`) chỉ qua `app_ui/format.py`.
- Thuật toán không bao giờ nằm trong `app_ui/`: khối chỉ gọi `hotpot/`.

## 4. File chung chỉ một người sửa

Chỉ leader (Phát) sửa, kể cả khi chỉ thêm một dòng. Cần thay đổi thì ghi vào issue để leader làm.

- `docs/` (Long được đồng duyệt, nhưng sửa nội dung phải có issue)
- `tests/fixtures/expected_demo.json`, `data/menu_demo.csv`, `data/broths_demo.csv`, `data/presets_demo.json`
- `requirements.txt`, `pyproject.toml`
- `AGENTS.md`, `CLAUDE.md`, `.agents/`, `.claude/`, `.github/`, `.githooks/`, `workflow/`

Ngoại lệ duy nhất trong `workflow/`: chủ module được ghi vào `workflow/memory/code/<khu vực của mình>.md` (ví dụ Long ghi `astar.md`, Phúc ghi `abc.md`) trong PR của mình, theo `workflow/memory/code/README.md`. Quyết định (`decisions.md`) thì thành viên đề xuất nội dung trong PR hoặc issue, leader ghi.
