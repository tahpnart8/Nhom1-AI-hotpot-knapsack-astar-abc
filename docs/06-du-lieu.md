# 06 – Dữ liệu

## 1. Dữ liệu demo đã có trong repo

### `data/menu_demo.csv`: 34 món minh hoạ

Giá không phải của quán cụ thể nào.

Các cột: `id, ten, nhom, gia_phan, gam_phan, co_nua_phan, gia_nua_phan`.

- 7 nhóm món: Bò, Heo, Hải sản, Viên & đậu hũ, Rau & nấm, Tinh bột, Món lạ.
- 3 món không có nửa phần: Bắp Mỹ (`rn6`), Mì kéo tay (`tb1`), Mì gói (`tb2`).
- Giá nửa phần đã tính sẵn bằng `round(0.55 * gia / 1000) * 1000`.

### `data/broths_demo.csv`: 4 vị nồi

Mala cay 99.000, Cà chua 89.000, Nấm 89.000, Xương hầm 79.000.

- Nồi 2 ngăn (Mala + Cà chua) = 188.000.
- Nồi 4 ngăn = 356.000.

### `data/presets_demo.json`: bàn mẫu

- `appetite_g`: `{"it": 300, "vua": 450, "nhieu": 600}`
- `ban_4_nguoi`:
  - Ngân sách 1.200.000, nồi 2 ngăn.
  - An (vừa), Bình (nhiều), Chi (ít), Dũng (vừa).
  - Bình chọn của từng người lưu theo dạng `{dish_id: 1|2}`.
- `ban_10_nguoi`:
  - Ngân sách 3.000.000, nồi 4 ngăn.
  - 10 người: An, Bình, Chi, Dũng, Giang, Hà, Khoa, Linh, Minh, Nam.

Kết quả chuẩn của hai bàn này nằm ở `tests/fixtures/expected_demo.json` (tóm tắt ở `01-mo-hinh-toan.md`, mục 9).

## 2. Menu thật cho Chương 5 (chưa có)

- Nhóm thu thập 40–80 món từ một quán và một chi nhánh cụ thể. Ghi ngày thu thập.
- File `data/menu.csv`, cùng các cột với `menu_demo.csv`, thêm cột `nguon` (chi nhánh, ngày).
- Khối lượng mỗi phần là ước lượng. Ghi cách ước lượng vào báo cáo.
- **Quy tắc quy đổi đã chốt (2026-12-15)**, để menu thật vừa mô hình mà không đổi thuật toán:
  - Giữ quy tắc giá nửa phần = round(0,55·giá/1000)·1000 (bất biến của mô hình). Cột `gia_nua_phan` tính theo quy tắc này; giá nửa phần thật của quán chỉ ghi chú trong cột `nguon`.
  - Món chỉ bán nửa phần: coi một nửa phần là một phần, `co_nua_phan = 0`.
  - Phí tính theo đầu người (ví dụ quầy gia vị) không phải món: người dùng nhập ngân sách **đã trừ** phí này; app ghi chú điều đó cạnh ô ngân sách.
  - Giá vị nước lẩu lấy theo nồi 4 ngăn (`broths.csv` cùng cột với `broths_demo.csv`).
  - Bỏ combo, đồ uống, tráng miệng, ưu đãi theo giờ.
  - Đối chiếu giá tại một chi nhánh cụ thể trước khi đưa vào repo.
- **Không đưa tên thương hiệu vào tên app.** Trong báo cáo có thể ghi "dữ liệu thu thập từ một chuỗi lẩu tại TP.HCM, ngày …".

## 3. Bộ sinh dữ liệu thực nghiệm `experiments/generator.py`

Mỗi bộ dữ liệu (instance) sinh từ một config và một seed, rồi lưu ra JSON. Chạy lại với cùng seed phải ra đúng file cũ.

**Tên file:** `{dataset}_n{n}_p{people}_{score}_{tight}_s{seed}.json`, ví dụ `D2_n40_p10_rand_both_s3.json`.

**Seed:** `numpy.random.default_rng([n, people, score_code, tight_code, seed])` để mỗi cấu hình có luồng ngẫu nhiên riêng, ổn định.

### 3.1 Sinh món (n món)

- Nhóm món của món i = `i % 7`. Khoảng giá theo nhóm (đ):

  | Nhóm | Giá |
  |---|---|
  | Bò | 120.000–220.000 |
  | Heo | 80.000–130.000 |
  | Hải sản | 90.000–190.000 |
  | Viên & đậu hũ | 50.000–80.000 |
  | Rau & nấm | 35.000–70.000 |
  | Tinh bột | 25.000–45.000 |
  | Món lạ | 60.000–120.000 |

  Giá làm tròn tới nghìn.
- Khối lượng 100–300 g, làm tròn tới 10 g.
- 80% món có nửa phần. Giá nửa phần = 55% giá phần, làm tròn tới nghìn.
- **Đã chốt: sinh tổng hợp cho mọi n** (không lấy mẫu từ `menu_demo.csv`), để mọi bộ cùng một cách sinh.

### 3.2 Sinh người và bình chọn

- Mỗi người chọn ngẫu nhiên một mức sức ăn: ít 300 / vừa 450 / nhiều 600 g.
- Mỗi người thích 6–10 món, trong đó khoảng 30% là Rất thích (2), còn lại là Thích (1).
- Điểm món `V_d = tổng bình chọn × 10`.
- Nồi: 2 ngăn (188.000) nếu ≤ 6 người, 4 ngăn (356.000) nếu đông hơn.

### 3.3 Ba kiểu điểm (`score`)

Cơ sở: Pisinger (2005). Dữ liệu càng tương quan giữa giá trị và trọng lượng thì càng khó cho thuật toán chính xác.

| Mã | Cách sinh |
|---|---|
| `rand` | Bình chọn như 3.2, chọn món ngẫu nhiên đều. Dạng dễ nhất. |
| `weak` | Món được chọn để thích với xác suất tỉ lệ `0.5 + price / max_price`, nên món đắt được thích nhiều hơn một chút. |
| `strong` | Mỗi lượt thích chọn món **đắt nhất trong 3 món ngẫu nhiên** mà người đó chưa thích; sau đó mọi món có ít nhất một phiếu được đặt `V_override[d] = 10 · max(1, round_half_up(price_d / 40_000))` (V_d cuối, đã gồm ×10; `12` chốt 2, 19). Điểm gần tỉ lệ với giá nên cận của A\* kém sắc. |

**Đã chốt (2026-12-15):** `strong` theo đúng bản pilot JS (`reference/quy_trinh_thuc_nghiem.html`, hàm `generate`); `weak` và `both` theo bảng trên và mục 3.4. Bản thử Python cho thấy `strong` làm A\* chạm giới hạn từ n = 40 với bàn 10–20 người, đúng mục đích của D3.

### 3.4 Ba kiểu độ chật (`tight`)

| Mã | Ngân sách |
|---|---|
| `money` | Khoảng 200.000 đ/người. Sức ăn dư, tiền chặn. |
| `gram` | Khoảng 450.000 đ/người. Sức ăn chặn. |
| `both` | Hiệu chỉnh để hai giới hạn gần chạm cùng lúc. Đề xuất: B = tiền nồi + 0,9 × tiền của nghiệm tham lam khi **bỏ ràng buộc tiền** (chỉ còn sức ăn). |

Mọi lần chạy ghi thêm `util_money = tiền dùng / capM` và `util_gram = gam dùng / capG` vào `results.csv`, để chứng minh kiểu độ chật đúng như tên.

### 3.5 Các nhóm bộ dữ liệu

| Bộ | Mục đích | Cấu hình | Số bộ |
|---|---|---|---|
| D1 – Nhỏ | Kiểm chứng tính đúng | n = 10–20, 3–5 người, `rand`, khoảng 300.000 đ/người | 30 |
| D2 – Quy mô | Khả năng mở rộng | n ∈ {20, 40, 60, 80, 120} × người ∈ {4, 10, 20}, `rand`, khoảng 300.000 đ/người (ngân sách và sức ăn tăng theo số người) | 5 × 3 × 10 = 150 |
| D3 – Độ khó | Ảnh hưởng cấu trúc dữ liệu | n = 40, 10 người, 3 kiểu điểm × 3 kiểu độ chật | 3 × 3 × 10 = 90 |
| D4 – Kinh điển (**không làm**, ghi vào hướng phát triển) | Đối chiếu tài liệu | Trường hợp 0/1: mỗi món tối đa 1 phần, không nửa phần (S_d = 1); sinh theo Pisinger, n = 50–500 | 10 bộ mỗi cỡ |

Đã chốt bỏ D4 (2026-12-15) để dồn thời gian cho D1–D3.

### 3.6 Schema file instance (JSON)

```json
{
  "meta": {"id": "D2_n40_p10_rand_both_s3", "dataset": "D2", "n": 40, "people": 10,
           "score": "rand", "tight": "both", "seed": 3, "generator_version": "1.0"},
  "r": 0.6,
  "budget": 3000000,
  "pot_price": 356000,
  "dishes": [{"id": "d01", "name": "Món 1", "cat": "Bò", "price": 169000, "g": 200, "half": true, "hp": 93000}],
  "appetites_g": [450, 600, 300],
  "votes": [{"d01": 2, "d07": 1}],
  "V_override": null
}
```

`V_override` (dict `dish_id -> V`) chỉ dùng cho kiểu `strong`. Nếu có thì `build_problem` dùng giá trị này thay cho `tổng vote × 10`.

## 4. OPT: `data/opt.csv`

Các cột: `instance_id, opt, opt_proven, solver, solver_time_s, n_vars`.

Tính một lần bằng `experiments/compute_opt.py` (PuLP). Thực nghiệm đọc từ file này để tính gap.
