# 01 – Mô hình toán (nguồn sự thật)

Mọi code (thuật toán, thực nghiệm, app) phải tính đúng theo file này. Code tham chiếu: các hàm `qty`, `costOf`, `gramOf`, `utility`, `valOf`, `buildProblem` trong `reference/demo_chot_mon_lau.html`.

## 1. Dữ liệu đầu vào

| Ký hiệu | Ý nghĩa | Ví dụ |
|---|---|---|
| Menu | Món đồ nhúng: id, tên, nhóm món | `bo1`, Ba chỉ bò Mỹ, nhóm Bò |
| `price_d` | Giá một phần (đ, int) | 169.000 |
| `g_d` | Khối lượng một phần (g) | 200 |
| `half_d` | Món có bán nửa phần không | true |
| `hp_d` | Giá nửa phần = `round(0.55 * price / 1000) * 1000` (0 nếu không có nửa phần) | 93.000 |
| Người | Tên và sức ăn: `it` 300 g, `vua` 450 g, `nhieu` 600 g | Bàn 10 người = 4.650 g |
| `B` | Ngân sách cả bàn, gồm tiền nồi | 3.000.000 |
| Nồi | 1, 2 hoặc 4 ngăn; tiền nồi = tổng giá vị của các ngăn | 4 ngăn = 356.000 |
| Bình chọn | `vote[p][d]` thuộc {0, 1, 2}: Không / Thích / Rất thích | |
| `r` | Hệ số giảm cho mỗi đĩa thêm, mặc định 0,6 (cho chỉnh 0,5–0,8) | |

Giá nồi demo: Mala cay 99.000, Cà chua 89.000, Nấm 89.000, Xương hầm 79.000 (xem `data/broths_demo.csv`).

## 2. Biến quyết định: mỗi món một biến nguyên

**Nhận xét then chốt:** không bao giờ cần gọi hai nửa phần của cùng một món. Hai nửa tốn 110% giá một phần nguyên mà lượng ăn như nhau. Vì vậy mọi lượng 0; 0,5; 1; 1,5; 2… đều viết được thành *một số phần nguyên cộng tối đa một nửa phần*.

Do đó mỗi món d có đúng **một biến nguyên** `s_d ∈ {0, 1, …, S_d}`:

- Nếu món có nửa phần: `s_d` = số nửa phần quy đổi, và lượng gọi `q_d = s_d / 2`.
- Nếu món không có nửa phần (mì gói, mì kéo tay, bắp Mỹ): mỗi bước là một phần nguyên, và `q_d = s_d`.

Không cần ràng buộc "chọn tối đa 1" nào, vì bản thân biến đã là mức số lượng.

## 3. Tiền, khối lượng, điểm theo s

```
qty(d, s)    = s/2            nếu half_d, ngược lại s
cost(d, s)   = floor(s/2)*price_d + (s % 2)*hp_d     nếu half_d
             = s*price_d                              nếu không
gram(d, s)   = qty(d, s) * g_d
V_d          = (tổng vote của cả bàn cho món d) * 10
u(q, r)      = Σ_{k=0}^{⌊q⌋−1} r^k  +  (q − ⌊q⌋) * r^{⌊q⌋}
value(d, s)  = V_d * u(qty(d, s), r)
```

Diễn giải `u`: đĩa nguyên thứ k được r^(k−1) lần giá trị đĩa đầu; nửa đĩa được nửa giá trị của đĩa đang dở.

Với r = 0,6: u(0,5) = 0,5; u(1) = 1; u(1,5) = 1,3; u(2) = 1,6; u(2,5) = 1,78; u(3) = 1,96.

Python tham khảo, bám đúng bản JS:

```python
def utility(q: float, r: float) -> float:
    u, k = 0.0, 0
    while q - k >= 1:
        u += r ** k
        k += 1
    return u + (q - k) * r ** k
```

### Ví dụ: Ba chỉ bò Mỹ ở bàn mẫu 10 người (V = 10 × 10 = 100, r = 0,6)

| s | Lượng | Cách gọi thật | Tiền | Điểm | Điểm thêm |
|---|---|---|---|---|---|
| 0 | 0 | không gọi | 0 | 0 | – |
| 1 | 0,5 | 1 nửa phần | 93.000 | 50 | +50 |
| 2 | 1 | 1 phần | 169.000 | 100 | +50 |
| 3 | 1,5 | 1 phần + 1 nửa phần | 262.000 | 130 | +30 |
| 4 | 2 | 2 phần | 338.000 | 160 | +30 |
| 5 | 2,5 | 2 phần + 1 nửa phần | 431.000 | 178 | +18 |
| 6 | 3 | 3 phần | 507.000 | 196 | +18 |

Bảng này nên có một test đơn vị so từng dòng.

## 4. Mô hình hoàn chỉnh

```
max   Σ_d value(d, s_d)
s.t.  Σ_d cost(d, s_d) ≤ B − tiền_nồi        (ràng buộc tiền)
      Σ_d gram(d, s_d) ≤ Σ_p sức_ăn(p)       (ràng buộc sức ăn)
      s_d ∈ {0, 1, …, S_d},  s_d nguyên
```

### Trần S_d (tự suy ra, không đặt tay)

`S_d` là mức lớn nhất mà **riêng món đó** vẫn vừa sức ăn và vừa ngân sách đồ nhúng:

```
S = m_d   (m_d = mức ghim tối thiểu, mặc định 0)
while gram(d, S+1) <= capG0 + 1e-9 and cost(d, S+1) <= capM0:
    S += 1
```

Trong đó `capM0 = B − tiền_nồi` và `capG0 = tổng sức ăn`. Bàn đông người thì S_d tự lớn hơn. Ví dụ ở bàn 10 người, Ba chỉ bò được tới s = 31 (15,5 phần).

## 5. Tiền xử lý trước khi tối ưu (`build_problem`)

1. Trừ tiền nồi khỏi ngân sách.
2. Bỏ món có V_d = 0, vì không ai thích thì gọi chỉ tốn tiền mà không thêm điểm.
3. Bỏ món bị **Bỏ món** (ban).
4. Món được **Ghim** với mức tối thiểu `m_d`:
   - Trừ `cost(d, m_d)` và `gram(d, m_d)` khỏi sức chứa ngay từ đầu.
   - Cộng `value(d, m_d)` vào `forced_value`.
   - Thuật toán chỉ tối ưu **mức tương đối** `t = s − m_d`, với t ∈ {0..T_d} và T_d = S_d − m_d.
5. Với mỗi món còn lại, tạo sẵn ba mảng theo t:

   ```
   c[t] = cost(d, m+t) − cost(d, m)
   g[t] = gram(d, m+t) − gram(d, m)
   v[t] = value(d, m+t) − value(d, m)
   ```

6. Tính cho mỗi món hai số dùng cho cận của A\*:
   - `step_c` = tiền rẻ nhất một bước có thể tốn = `min(hp, price − hp)` nếu có nửa phần, ngược lại `price`.
   - `step_g` = `g/2` nếu có nửa phần, ngược lại `g`.
7. Nếu sau khi trừ ghim mà sức chứa tiền hoặc gam bị âm, bài **vô nghiệm**. App báo một trong hai:
   - "Ngân sách chưa đủ tiền nồi" nếu B < tiền nồi.
   - "Các món đã ghim đã vượt ngân sách hoặc sức ăn" trong trường hợp còn lại.

Tổng điểm hiển thị cho người dùng = giá trị thuật toán tìm được + `forced_value`.

## 6. Vì sao điểm phải giảm dần

Đĩa thứ hai của cùng một món luôn ít "đã" hơn đĩa đầu. Đây là lợi ích cận biên giảm dần.

Nếu mọi đĩa được điểm như nhau (r = 1), thuật toán dồn tiền vào vài món rẻ tính theo điểm. Ví dụ ở bàn 4 người với r = 1, tối ưu là 405 điểm nhưng chỉ có 2 món: 4,5 phần ba chỉ bò và 9 gói mì. Ví dụ dễ kể hơn: chỉ gọi 18 gói mì (1.800 g, 450.000 đ) đã được 360 điểm, cao hơn đơn tối ưu thật với r = 0,6 (295 điểm).

Khi điểm giảm dần, sau 1–3 đĩa thì món khác trở nên đáng gọi hơn, nên đơn gọi tự nhiên đa dạng.

## 7. Phân loại và liên hệ 4 biến thể

- **Bounded Knapsack đa chiều (2 ràng buộc)**: mỗi món lấy được nhiều đơn vị có giới hạn. Khác sách ở chỗ hàm lợi ích lõm thay vì tuyến tính.
- **Tương đương dạng 0/1:** viết mỗi "bước thêm" (mỗi nửa phần) thành một biến 0/1 với điểm giảm dần. Đây là cách tuyến tính hoá chính xác cùng mô hình; nhóm dùng biến nguyên vì gọn và hiểu trực tiếp.
- **Trường hợp đặc biệt 0/1 Knapsack hai ràng buộc:** mỗi món tối đa 1 phần, không có nửa phần (S_d = 1). Nhờ vậy cùng một bộ code chạy được dữ liệu kinh điển (bộ D4).
- **Không dùng Unbounded hay Bounded tuyến tính kiểu sách:** điểm tuyến tính dẫn đến dồn món, và giá nửa phần không tỉ lệ thuận với lượng.
- **Fractional:** không chọn làm bài toán, nhưng chính là công cụ dựng cận cho A\* (xem `02-thuat-toan-astar.md`).

## 8. Giả định và hạn chế (ghi trong báo cáo)

- Khối lượng mỗi phần và sức ăn mỗi người là ước lượng (3 mức).
- r = 0,6 và tỉ lệ giá nửa phần 55% là giả định của nhóm. Có làm thí nghiệm độ nhạy theo r (KB6).
- Điểm cộng dồn theo đầu người, nên món nhiều người thích vừa vừa thắng món một người rất thích. App hiển thị "Ai được ăn món mình thích" để thấy ai thiệt, nhưng không ép công bằng.
- Không có ràng buộc "≥", món đi cặp hay combo (ngoài phạm vi).

## 9. Kết quả chuẩn trên dữ liệu demo (r = 0,6)

| | Bàn 4 người | Bàn 10 người |
|---|---|---|
| Ngân sách / tiền nồi | 1.200.000 / 188.000 (2 ngăn) | 3.000.000 / 356.000 (4 ngăn) |
| capM / capG | 1.012.000 đ / 1.800 g | 2.644.000 đ / 4.650 g |
| Số món vào bài (V > 0) / tổng số mức | 30 / 491 | 34 / 1.415 |
| **Điểm tối ưu** | **295** | **1.089** |
| Cận gốc UB | 305 | 1.092,3 |
| Tiền gồm nồi / gam | 1.193.000 / 1.800 | 2.988.000 / 4.650 |
| Tổng số phần | 11 | 26,5 |
| ABC (seed 7, demo) | 292 | 1.074,6 |

- Bàn 10 người, ngân sách 3.600.000: tối ưu 1.091,4. Thêm 600.000 đ gần như không tăng điểm vì sức ăn đã đầy.
- Chi tiết từng món của nghiệm tối ưu: `tests/fixtures/expected_demo.json`. Nếu có nghiệm hoà điểm, danh sách món có thể khác; **test so giá trị, không so danh sách**.
