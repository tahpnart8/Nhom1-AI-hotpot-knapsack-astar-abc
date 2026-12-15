# reference/ – Code tham chiếu đã kiểm chứng

Hai file HTML tự chứa, mở trực tiếp bằng trình duyệt (không cần server).

## `demo_chot_mon_lau.html`

Bản demo hoàn chỉnh viết bằng JavaScript. Đây là **nguồn logic chuẩn để port sang Python**.

| Hàm JS | Port sang |
|---|---|
| `qty`, `costOf`, `gramOf`, `utility`, `valOf`, `buildProblem` | `hotpot/model.py` |
| `astar(P, {incumbent, nodeLimit, timeLimit, boundOnly})` | `hotpot/astar.py` |
| `abc(P, {SN, limit, MCN, seed})` (gồm `repair`) | `hotpot/abc_colony.py`, `hotpot/greedy.py` |
| `solve(P, mode, quick)` | `hotpot/solver.py` |
| `renderResult`, `renderLevels`, `renderAlgo`, nút `whatif`, `compare` | `app.py` và các khối trong `app_ui/` (giao diện) |
| `DISHES`, `BROTHS`, `PRESETS`, `APP` | đã xuất ra `data/*.csv`, `data/presets_demo.json` |

Kết quả đã kiểm chứng (r = 0,6): bàn 4 người tối ưu **295**, bàn 10 người tối ưu **1.089**. Chi tiết ở `tests/fixtures/expected_demo.json`.

Khác biệt cho phép khi port:

- Bộ sinh số ngẫu nhiên: không cần trùng `mulberry32`.
- Số nút A\* có thể lệch nhẹ nếu thứ tự hoà trong heap khác.
- Điểm tối ưu phải trùng.

## `quy_trinh_thuc_nghiem.html`

Trang mô tả quy trình 9 bước của Chương 4, bảng kịch bản KB1–KB6, và phần chạy thử pilot ngay trên trình duyệt (sinh dữ liệu → OPT → A\*/ABC/tham lam → results.csv → bảng → hình → Wilcoxon).

Bộ sinh dữ liệu trong pilot là **bản rút gọn**. Bộ sinh thật theo `docs/06-du-lieu.md`. Số liệu của pilot không dùng để báo cáo.
