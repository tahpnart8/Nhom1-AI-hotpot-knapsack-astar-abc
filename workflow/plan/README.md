# Kế hoạch thực hiện đồ án

Lộ trình từ tài liệu tới app chạy được, thực nghiệm xong và báo cáo nộp được: làm gì, theo thứ tự nào, ai làm, việc nào phụ thuộc việc nào. Thư mục này không mô tả hệ thống (việc của `docs/`) và không ghi lý do (việc của `workflow/memory/decisions.md`). **Chỉ leader sửa thư mục này.**

Thước đo cuối cùng: [barem.md](barem.md) (barem chấm điểm của thầy).

> **Trạng thái: BẢN ĐỀ XUẤT (2026-12-15).** Phân công module và mã việc dưới đây là điểm xuất phát. Leader nghiên cứu kỹ thực nghiệm, đồng nhất tài liệu, chốt lại bảng này rồi mới mở issue. Khi chốt, xoá dòng này.

## Mốc thời gian

Leader điền ngày khi chốt.

| Giai đoạn | Mục tiêu | Ngày |
| --- | --- | --- |
| P0. Khởi tạo repo | Khung repo, luật làm việc, khung code đủ chữ ký | 2026-12-15 (đã xong) |
| P1. Mô hình | `hotpot/data.py`, `hotpot/model.py` qua mọi test mô hình | |
| P2. Solver chuẩn | PuLP ra 295 và 1.089 | |
| P3. A\* | 295 / 1.089, trùng PuLP trên ≥ 30 bài nhỏ | |
| P4. ABC và tham lam | Nghiệm luôn hợp lệ, tái lập theo seed, ≥ 98% tối ưu trung bình | |
| P5. Chế độ giải | `solve()` đủ 3 chế độ, test đủ 3 kết cục của `auto` | |
| P6. Thực nghiệm | Mọi bảng, hình của chương thực nghiệm sinh lại được từ notebook | |
| P7. App Streamlit | Bàn 10 người ra 1.089 "đã chứng minh", đủ 9 khối | |
| P8. Báo cáo và slide | 40 đến 60 trang theo mẫu 4 chương, Turnitin dưới 20% | |

Tiêu chí "xong" chi tiết của từng giai đoạn: `docs/09-lo-trinh.md`.

## Ai làm gì

Chia theo module, mỗi người sở hữu trọn một module. Ai được sửa file nào: [so-huu.md](so-huu.md). Đọc trước khi bắt đầu bất kỳ issue nào.

| Module | Người | Phần chính | Số việc code |
| --- | --- | --- | --- |
| A. Mô hình và dữ liệu | Nguyễn Thùy Ngân | `data.py`, `model.py`, `reference.py`, khối app 6 và 9, menu thật | 6 |
| B. A\* và chế độ giải | Nguyễn Lê Hải Long | `astar.py`, tối ưu cận, `solver.py`, khối app 7 | 4 (nặng) |
| C. ABC và tham lam | Nguyễn Hoàng Phúc | `greedy.py`, `abc_colony.py`, "nếu đổi ngân sách", lý do chưa gọi, khối app 8 | 5 |
| D. App Streamlit | Trần Anh Tú | `app.py`, khối app 1 đến 5, deploy | 4 (nặng) |
| E. Thực nghiệm và nền móng | Trần Đức Phát (leader) | Repo, `experiments/`, chạy KB1 đến KB6, notebook phân tích | 6 |

**Review:** Phát hoặc Hải Long duyệt PR trong `hotpot/`, `experiments/`, `app.py`, `app_ui/`, `tests/`, `docs/`. File luật chơi (`.github/`, `AGENTS.md`, `.agents/`, `.claude/`, `workflow/`, `requirements.txt`) chỉ Phát duyệt. Không ai tự duyệt PR của mình.

## Danh sách việc (mã việc)

Mã có dạng `P<giai đoạn>-<module><số>`, ví dụ `P3-B1`. Mỗi việc là một issue; thân issue có dòng `Plan item: P3-B1`. Cột Issue điền khi đã tạo.

| Mã | Việc | Module | Phụ thuộc | Issue |
| --- | --- | --- | --- | --- |
| P0-E1 | Khởi tạo repo, luật làm việc, khung code | E | | (commit khởi tạo) |
| P1-A1 | `hotpot/data.py`: đọc menu, nồi, bàn mẫu, file instance | A | P0-E1 | |
| P1-A2 | `hotpot/model.py` + `tests/test_model.py` (bảng Ba chỉ bò, u(q), S = 31, 30/491 và 34/1.415 mức, ghim, ban, vô nghiệm, `check_feasible`) | A | P1-A1 | |
| P2-A1 | `hotpot/reference.py` + `tests/test_reference.py` (PuLP ra 295 và 1.089) | A | P1-A2 | |
| P3-B1 | `hotpot/astar.py` port từ bản JS + `tests/test_astar.py` (295 / 1.089, incumbent, giới hạn nút, vô nghiệm) | B | P1-A2 | |
| P3-B2 | Tối ưu cận bằng prefix theo tầng, tham số `bound` (min / gram / money) cho KB5, đo thời gian bàn 10 người | B | P3-B1 | |
| P4-C1 | `hotpot/greedy.py`: `repair` và `greedy` + test hợp lệ | C | P1-A2 | |
| P4-C2 | `hotpot/abc_colony.py` + `tests/test_abc.py` (hợp lệ, tái lập seed, ≥ 95% tối ưu bàn mẫu, history không giảm) | C | P4-C1 | |
| P5-B1 | `hotpot/solver.py` 3 chế độ + `tests/test_solver.py` (3 kết cục của auto) | B | P3-B1, P4-C2 | |
| P5-C1 | Lý do "chưa gọi" và đường cong ngân sách (logic, không giao diện; tên hàm leader thêm vào `docs/05` trước) | C | P5-B1 | |
| P6-E1 | `experiments/generator.py` + `make_datasets.py` (D1 đến D3) | E | P1-A1 | |
| P6-E2 | `experiments/compute_opt.py` → `data/opt.csv`; kiểm chéo A\* với PuLP trên D1 | E | P2-A1, P6-E1 | |
| P6-E3 | `experiments/run.py` (append, resume, `--pilot`, `check_feasible`) + `scenarios.yaml` | E | P5-B1, P6-E2 | |
| P6-E4 | Chạy pilot, chạy đầy đủ KB1 đến KB6 trên một máy cố định | E | P6-E3 | |
| P6-E5 | `experiments/analysis.ipynb`: bảng, hình, kiểm định cho chương thực nghiệm | E | P6-E4 | |
| P7-D1 | Khung app: `app.py`, `app_ui/state.py`, `app_ui/format.py`, khối 1 Bàn ăn, khối 2 Ngân sách và nồi | D | P1-A1 | |
| P7-D2 | Khối 3 Cách xếp món, khối 4 Menu và bình chọn | D | P7-D1 | |
| P7-D3 | Khối 5 Đơn gọi đề xuất (chứng nhận, hai thanh, bảng món, ghim / bỏ món, ai được ăn món thích) | D | P5-B1, P7-D2 | |
| P7-A1 | Khối 6 Một món được mã hoá thế nào | A | P7-D1 | |
| P7-B1 | Khối 7 Bên trong thuật toán, nút "So sánh 3 chế độ" | B | P5-B1, P7-D1 | |
| P7-C1 | Khối 8 Nếu đổi ngân sách thì sao, mục "Được thích nhưng chưa gọi" | C | P5-C1, P7-D3 | |
| P7-A2 | Khối 9 Mô hình đang chạy (công thức, giải thích) | A | P7-D1 | |
| P7-A3 | Menu thật `data/menu.csv` (40 đến 80 món, ghi nguồn, ngày) và nút nạp trong app | A | P1-A1 | |
| P7-D4 | Rà soát toàn app theo kịch bản demo `docs/07` mục 7, deploy (nếu nhóm chọn) | D | mọi P7 | |

## Báo cáo

Mục lục đầy đủ 6 chương của nhóm và người viết từng mục: [muc-luc-bao-cao.md](muc-luc-bao-cao.md). Mỗi người viết phần gắn với code của mình, để cột C-Task distribution và R-Chapter khớp nhau.

## Cách làm một issue code

1. Nhận issue (assignee là mình), chạy skill `hotpot-start-task`: tạo nhánh từ `main` mới nhất, chép nguyên danh sách file được sửa của issue.
2. Cho AI đọc đúng các tài liệu issue liệt kê. Tên hàm và chữ ký lấy từ `docs/05-kien-truc-code.md`; công thức lấy từ `docs/01-mo-hinh-toan.md`; logic bám `reference/demo_chot_mon_lau.html`. Tài liệu thiếu hoặc mâu thuẫn thì hỏi trong issue, không tự chọn.
3. Viết test cùng lúc với code. Chạy `ruff check .` và `pytest -q`.
4. Mở PR bằng skill `hotpot-open-pr`. Chờ duyệt; sửa theo góp ý; người duyệt rebase merge (mọi commit của bạn được giữ trên `main`).

## Nguyên tắc để không chặn nhau

- P0 đã tạo sẵn mọi file của `hotpot/` và `experiments/` với đúng chữ ký; các việc sau chỉ điền thân hàm. Không thêm hàm công khai, không đổi chữ ký.
- Việc ghi ở cột **Phụ thuộc** là phụ thuộc cứng: phải có trên `main` rồi mới bắt đầu (skill `hotpot-start-task` dừng và gắn `blocked` nếu chưa). Các hàm khác mà việc của mình chỉ gọi tới (không ghi ở cột Phụ thuộc) là phụ thuộc mềm: nếu còn ném `NotImplementedError` thì phần của mình hiện lỗi đó, hoặc test bằng dữ liệu kỳ vọng trong `tests/fixtures/expected_demo.json`, không tự viết thay.
- PR nhỏ, merge sớm. Kéo `main` về mỗi sáng.
- Vướng quyết định: bình luận trong issue, gắn nhãn `needs-leader-decision`, làm tiếp phần khác trong lúc chờ.
