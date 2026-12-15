# 09 – Lộ trình thực hiện và tiêu chí xong

Đánh dấu `[x]` khi xong. Bước 3 và 4 làm song song được vì chỉ cần chung bước 2. Khung app (bước 7) dựng sớm được với dữ liệu demo.

## Giai đoạn 0 – Khởi tạo repo

- [ ] Tạo repo `hotpot-knapsack-astar-abc`, chép bộ tài liệu này vào.
- [ ] `requirements.txt`, `.gitignore`, `pyproject.toml` (cấu hình pytest).
- [ ] Tạo khung thư mục như `05-kien-truc-code.md` mục 1, với các file rỗng có docstring.
- **Xong khi:** `pytest -q` chạy được (chưa có test cũng được), `streamlit run app.py` mở trang trắng có tiêu đề.

## Giai đoạn 1 – Mô hình (`hotpot/data.py`, `hotpot/model.py`)

- [ ] Đọc `menu_demo.csv`, `broths_demo.csv`, `presets_demo.json` thành `Instance`.
- [ ] `qty, cost_of, gram_of, utility, value_of, build_problem, check_feasible, to_order`.
- [ ] `test_model.py`: bảng Ba chỉ bò; u(q); S = 31 cho Ba chỉ bò ở bàn 10 người; bàn 4 người có 30 món vào bài và 491 mức; bàn 10 người có 34 món và 1.415 mức; ghim, ban, vô nghiệm.
- **Xong khi:** mọi test mô hình qua.

## Giai đoạn 2 – Solver chuẩn (`hotpot/reference.py`)

- [ ] PuLP/CBC như `04-solver-auto-reference.md` mục 2.
- **Xong khi:** PuLP in ra 295 (bàn 4 người) và 1.089 (bàn 10 người).

## Giai đoạn 3 – A\* (`hotpot/astar.py`)

- [ ] Port đúng bản JS, có tham số `incumbent`, `node_limit`, `time_limit`, `bound`.
- [ ] Tối ưu cận bằng prefix theo tầng nếu chậm (`02-thuat-toan-astar.md` mục 5).
- **Xong khi:** 295 / 1.089, và trùng PuLP trên ≥ 30 bài ngẫu nhiên nhỏ (4–6 người, 15–20 món). Đo thời gian bàn 10 người trong Python và ghi lại.

## Giai đoạn 4 – ABC và tham lam (`hotpot/abc_colony.py`, `hotpot/greedy.py`)

- [ ] Port đúng bản JS. `repair` dùng chung.
- **Xong khi:** nghiệm luôn hợp lệ; tái lập theo seed; ≥ 98% tối ưu trung bình trên các bài nhỏ ở giai đoạn 3.

## Giai đoạn 5 – Chế độ giải (`hotpot/solver.py`)

- [ ] `solve(P, mode, quick)` với 3 chế độ, status và U như `04`.
- **Xong khi:** test đủ 3 kết cục của `auto`.

## Giai đoạn 6 – Thực nghiệm (Phát)

- [ ] `experiments/generator.py` + `make_datasets.py` (D1–D3; D4 tuỳ chọn). Nhóm chốt công thức `weak`/`strong`/`both` trước.
- [ ] `compute_opt.py` → `data/opt.csv`.
- [ ] `run.py` (append, resume, `--pilot`, `check_feasible`).
- [ ] Chạy pilot, ước lượng thời gian, sửa lỗi.
- [ ] Chạy đầy đủ KB1–KB3, rồi KB4–KB6.
- [ ] `analysis.ipynb`: toàn bộ bảng, hình, kiểm định ở `08` mục 10.
- **Xong khi:** mọi bảng, hình của Chương 4 sinh lại được từ notebook với `results.csv` cuối cùng.

## Giai đoạn 7 – App Streamlit (`app.py`)

- [ ] Khối 1–5 trước (đủ để dùng), rồi 6–9.
- [ ] Nạp menu thật khi có `data/menu.csv`.
- **Xong khi:** bàn mẫu 10 người ra 1.089 và "đã chứng minh", và các nút Ghim, Bỏ món, đường cong, so sánh hoạt động.

## Giai đoạn 8 – Báo cáo và slide

- [ ] Chương 3 mô tả đúng code (ghi phương án tối ưu cận nếu có).
- [ ] Chương 4 theo `08`.
- [ ] Chương 5: kịch bản demo ở `07` mục 7, ảnh chụp app.
- [ ] Phụ lục tái lập: lệnh chạy, phiên bản thư viện, cấu hình máy.

## Gợi ý câu lệnh mở đầu cho Claude Code

- "Đọc CLAUDE.md và docs/01, 05. Làm Giai đoạn 0 và 1, viết test trước."
- "Port A\* từ reference/demo_chot_mon_lau.html sang hotpot/astar.py theo docs/02. Test phải ra 295 và 1089."
- "Viết experiments/run.py theo docs/08 mục 9, có --pilot và resume."
