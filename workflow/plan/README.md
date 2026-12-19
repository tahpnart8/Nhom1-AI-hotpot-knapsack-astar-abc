# Kế hoạch: ai làm gì, theo thứ tự nào

Chỉ leader sửa thư mục này. Cách làm một việc: [`HUONG-DAN.md`](../../HUONG-DAN.md). Barem của thầy: [barem.md](barem.md). Mục lục báo cáo và người viết: [muc-luc-bao-cao.md](muc-luc-bao-cao.md).

## 1. Ba sản phẩm phải nộp

Đồ án thiên về thuật toán. Mọi việc trong bảng mục 3 phục vụ một trong ba sản phẩm này:

| Sản phẩm | Chứng minh điều gì | Ở đâu |
| --- | --- | --- |
| **Thuật toán tự cài đặt** | A\* luôn ra tối ưu (295, 1.089, trùng PuLP); ABC luôn hợp lệ và gần tối ưu | `hotpot/`, `tests/` |
| **Thực nghiệm** | Khi nào dùng thuật toán nào: chất lượng, thời gian, quy mô, tham số, có kiểm định | `experiments/`, `reports/` |
| **App giải bài thực tế** | Một bàn ăn thật gọi món bằng ba chế độ, có chứng nhận chất lượng | `app.py`, `app_ui/` |

Báo cáo và slide viết từ ba sản phẩm này (giai đoạn P8).

## 2. Người và module

| Module | Người | GitHub | Phần chính |
| --- | --- | --- | --- |
| A. Mô hình và dữ liệu | Nguyễn Thúy Ngân | `loopy-tnw` | `data.py`, `model.py`, `reference.py`, khối app 6 và 9, menu thật |
| B. A\* và chế độ giải | Nguyễn Lê Hải Long | `Contest451` | `astar.py`, tối ưu cận, `solver.py`, khối app 7 |
| C. ABC và tham lam | Nguyễn Hoàng Phúc | `PmSubin` | `greedy.py`, `abc_colony.py`, đường cong ngân sách, khối app 8 |
| D. App Streamlit | Trần Anh Tú | `tranannhtu21012006` | `app.py`, khối app 1 đến 5 |
| E. Thực nghiệm và nền móng | Trần Đức Phát (leader) | `tahpnart8` | Repo, `experiments/`, chạy KB1–KB6, phân tích |

Phát duyệt mọi PR; Long đồng duyệt code và `docs/`. Không ai tự duyệt PR của mình.

## 3. Danh sách việc

Mã `P<giai đoạn>-<module><số>`. Mỗi việc là một issue; cột Issue điền khi tạo. Tiêu chí "xong" của từng giai đoạn: `docs/09-lo-trinh.md`.

| Mã | Việc | Module | Phụ thuộc | Issue |
| --- | --- | --- | --- | --- |
| P0-E1 | Khởi tạo repo, quy trình, khung code, chốt quyết định | E | | #1, #3, #5, #7, #9 |
| P1-A1 | `hotpot/data.py`: đọc menu, nồi, bàn mẫu, file instance | A | | #11 |
| P1-A2 | `hotpot/model.py` + `tests/test_model.py` (bảng Ba chỉ bò, u(q), S = 31, 30/491 và 34/1.415 mức, ghim, ban, vô nghiệm) | A | P1-A1 | #12 |
| P2-A1 | `hotpot/reference.py` + test (PuLP ra 295 và 1.089) | A | P1-A2 || #18 |
| P3-B1 | `hotpot/astar.py` port từ bản JS + `tests/test_astar.py` (295 / 1.089, incumbent, giới hạn nút) | B | P1-A2 | #13 |
| P3-B2 | Tối ưu cận bằng prefix theo tầng (**bắt buộc**, giá trị cận trùng hệt bản tuyến tính) | B | P3-B1 || #19 |
| P4-C1 | `hotpot/greedy.py`: `repair`, `greedy` + test | C | P1-A2 | #14 |
| P4-C2 | `hotpot/abc_colony.py` + `tests/test_abc.py` (hợp lệ, tái lập seed, ≥ 95% tối ưu bàn mẫu) | C | P4-C1 || #20 |
| P5-B1 | `hotpot/solver.py` 3 chế độ + `tests/test_solver.py` | B | P3-B1, P4-C2 || #21 |
| P5-C1 | `hotpot/whatif.py`: `explain_unordered`, `budget_curve` + `tests/test_whatif.py` | C | P1-A2, (mềm) P5-B1 || #22 |
| P6-E1 | `experiments/generator.py`, `make_datasets.py` (D1–D3) | E | (mềm) P1-A1 | #15 |
| P6-E1b | Sinh 30 bộ D3 kiểu `both` (cờ `--both`) | E | P6-E1, P1-A2, P4-C1 || #23 |
| P6-E2 | `experiments/compute_opt.py` → `data/opt.csv`; kiểm chéo A\* với PuLP | E | P2-A1, P6-E1, (mềm) P3-B1 || #24 |
| P6-E3 | `experiments/run.py` + `scenarios.yaml` (append, resume, `--pilot`) | E | P5-B1, P6-E2 || #25 |
| P6-E4 | Chạy pilot, chạy đủ KB1–KB7 (khoảng 11–12 giờ máy) | E | P6-E3 || #26 |
| P6-E5 | `experiments/analysis.ipynb`: bảng, hình, kiểm định | E | P6-E4 || #27 |
| P7-D1 | Khung app: `app.py`, `app_ui/state.py`, `app_ui/format.py`, khối 1 Bàn ăn, khối 2 Ngân sách và nồi | D | (mềm) P1-A1 | #16 |
| P7-D2 | Khối 3 Cách xếp món, khối 4 Menu và bình chọn, nút chọn menu minh hoạ / thực tế | D | P7-D1, (mềm) P7-A3 || #28 |
| P7-D3 | Khối 5 Đơn gọi đề xuất | D | P5-B1, P7-D2 || #29 |
| P7-A1 | Khối 6 Một món được mã hoá thế nào | A | P7-D1 || #30 |
| P7-B1 | Khối 7 Bên trong thuật toán, "So sánh 3 chế độ" | B | P5-B1, P7-D1 || #31 |
| P7-C1 | Khối 8 Nếu đổi ngân sách thì sao, "Được thích nhưng chưa gọi" | C | P5-C1, P7-D3 || #32 |
| P7-A2 | Khối 9 Mô hình đang chạy | A | P7-D1 || #33 |
| P7-A3 | Menu thật `data/menu.csv`, `data/broths.csv` + test dữ liệu (nút chọn menu do Tú làm ở P7-D2) | A | P1-A1 || #34 |
| P7-C2 | Làm lại giao diện (theme, CSS, khối thương hiệu), đổi tên app thành AnhHaiđilẫu | C | P7-D3, P7-B1, P7-C1 || #60 |
| P7-D4 | Rà toàn app theo kịch bản demo `docs/07` mục 7 | D | mọi P7 || #35 |

## 4. File của ai

Chỉ sửa file của module mình và file issue cho phép. File của người khác chỉ được gọi.

| File | Module |
| --- | --- |
| `hotpot/data.py`, `model.py`, `reference.py`; `tests/test_data.py`, `test_model.py`, `test_reference.py`, `test_menu_that.py`, `test_app_encoding.py`, `test_app_model_info.py`; `data/menu.csv`, `data/broths.csv`; `app_ui/encoding.py` (khối 6), `app_ui/model_info.py` (khối 9) | A |
| `hotpot/astar.py`, `solver.py`; `tests/test_astar.py`, `test_solver.py`, `test_app_internals.py`; `app_ui/internals.py` (khối 7) | B |
| `hotpot/greedy.py`, `abc_colony.py`, `whatif.py`; `tests/test_greedy.py`, `test_abc.py`, `test_whatif.py`, `test_app_whatif.py`; `app_ui/whatif.py` (khối 8) | C |
| `app.py`, `app_ui/state.py`, `format.py`; `tests/test_app_format.py`, `test_app_mode_menu.py`, `test_app_order.py`, `test_app_demo.py`; `table.py`, `budget_pot.py`, `mode.py`, `menu_vote.py`, `order.py` (khối 1–5) | D |
| `experiments/`, `results/`, `reports/`, `data/instances/`, `data/opt.csv`, `tests/test_smoke.py`, `test_experiments.py` | E |
| Dùng chung, **chỉ leader sửa**: `docs/`, `tests/fixtures/`, `data/*_demo.*`, `requirements.txt`, `pyproject.toml`, file quy trình (`AGENTS.md`, `HUONG-DAN.md`, `.agents/`, `.claude/`, `.github/`, `.githooks/`, `workflow/`) | E |

Các khối app gặp nhau thế nào: `app.py` gọi hàm `render(...)` của mỗi file khối (Tú tạo sẵn chữ ký ở P7-D1, chủ khối điền thân); trạng thái chung chỉ qua `app_ui/state.py`; định dạng số chỉ qua `app_ui/format.py`.

## 5. Để không chặn nhau

- Giai đoạn 0 đã tạo sẵn mọi hàm của `hotpot/` và `experiments/` đúng chữ ký; các việc sau chỉ điền thân.
- Cột **Phụ thuộc** là phụ thuộc cứng: phải có trên `main` rồi mới bắt đầu. Ghi "(mềm)" thì bắt đầu được ngay, phần cần hàm đó làm sau cùng. Hàm khác mình chỉ gọi tới mà chưa xong (còn `NotImplementedError`) thì test bằng `tests/fixtures/expected_demo.json`, không tự viết thay.
- PR nhỏ, merge sớm. Vướng thì bình luận trong issue, gắn `blocked`, nhắn Phát.
