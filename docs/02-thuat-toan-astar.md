# 02 – Thuật toán A\*

Code tham chiếu: hàm `astar(P, opt)` trong `reference/demo_chot_mon_lau.html`. Port sang `hotpot/astar.py`.

## 1. Không gian trạng thái

- **Thứ tự xét món:** sắp các món theo hiệu quả của bước đầu tiên, giảm dần:
  `eff_d = v[1] / (c[1]/capM + g[1]/capG)` (dùng `max(cap, 1)` để tránh chia 0). Món có T_d = 0 thì `eff = 0`.
- **Trạng thái (nút):** `(k, value, rem_money, rem_gram, parent, level)`. Nghĩa là đã quyết định xong lượng của k món đầu theo thứ tự trên, đang có `value` điểm, còn `rem_money` đ và `rem_gram` g.
- **Gốc:** `k = 0`, `value = 0`, còn đủ `capM` và `capG`.
- **Mở rộng:** nút ở tầng k sinh các con ứng với `t = 0, 1, …, T` của món thứ k, **dừng ngay** khi `rem − c[t]` hoặc `rem − g[t]` âm. Hai mảng c, g tăng theo t, nên `break` là đúng.
- **Đích:** `k == D` (đã quyết định đủ D món). Cây sâu đúng D tầng.

## 2. Hàm đánh giá

Bài cực đại, nên dùng dạng `f = value + UB(k, rem_money, rem_gram)` và **lấy nút có f lớn nhất**.

Khi viết báo cáo theo dạng chi phí của sách: g = phần điểm đã bỏ lỡ so với cận gốc, h = phần điểm còn lại trừ UB. Chọn f lớn nhất tương đương chọn g + h nhỏ nhất.

### UB = min(cận theo gam, cận theo tiền)

Liệt kê mọi **bước tăng** của các món: với mỗi món d và mỗi t = 1..T_d, bước có:

- `k = vị trí của món trong thứ tự`
- `dv = v[t] − v[t−1]` (giảm dần trong từng món, vì u lõm)
- `w_gram = step_g`
- `w_money = step_c`

Cận theo một tài nguyên (bài **Fractional knapsack** nới lỏng):

```
def greedy_bound(steps_sorted_by_ratio, k, cap):
    # chỉ lấy các bước của món ở tầng >= k
    s = 0
    for st in steps_sorted_by_ratio:
        if st.k < k: continue
        if st.w <= cap: cap -= st.w; s += st.dv
        else: s += st.dv * cap / st.w; break
    return s
```

- Cận theo gam: danh sách bước sắp theo `dv / step_g` giảm dần, sức chứa = `rem_gram`.
- Cận theo tiền: danh sách bước sắp theo `dv / step_c` giảm dần, sức chứa = `rem_money`.
- `UB = min(bound_gram, bound_money)`.

### Vì sao admissible (không bao giờ đánh giá thấp)

Mỗi cận là lời giải tối ưu của một bài **đã nới lỏng**: bỏ bớt một ràng buộc, cho lấy phần lẻ, và tính mỗi bước bằng chi phí rẻ nhất có thể. Cụ thể:

- Một nửa phần lẻ tốn `hp` = 55% giá.
- Bước hoàn thành phần nguyên tốn `price − hp` = 45% giá.
- Lấy `min` của hai số này nên không bao giờ đánh giá cao chi phí thật.
- Gam của mỗi bước đúng bằng `g/2`.

Vì bài nới lỏng có tập nghiệm chứa tập nghiệm của bài thật, cận ≥ điểm thật còn kiếm được. Hệ quả: **nút đích đầu tiên lấy ra khỏi OPEN là nghiệm tối ưu**.

Lưu ý: cận Fractional theo tỉ lệ chỉ đúng khi điểm thêm trong mỗi món giảm dần (lõm). Nếu ai đó đổi u thành không lõm, cận có thể sai.

## 3. Vòng lặp chính

```
OPEN = max-heap theo (f, k)       # hoà f thì ưu tiên nút sâu hơn
push(root) nếu UB_root > L        # L = incumbent, mặc định -inf
expanded = 0
loop:
    if OPEN rỗng:
        status = 'incumbent_optimal' nếu L > -inf, ngược lại 'infeasible'
        U = L; break
    if generated >= node_limit hoặc hết thời gian:     # kiểm tra giờ mỗi 512 nút
        status = 'limit'; U = max(L, f(top)); break
    n = pop()
    if n.k == D: status = 'optimal'; goal = n; U = n.value; break
    expanded += 1
    x = món ở tầng n.k
    for t in 0..x.T:
        nm = n.rem_money − x.c[t]; ng = n.rem_gram − x.g[t]
        if nm < −1e-9 or ng < −1e-9: break
        nv = n.value + x.v[t]
        f  = nv + UB(n.k + 1, nm, ng)
        if f > L + 1e-9: push(con)
    open_max = max(open_max, len(OPEN))
truy vết parent từ goal để lấy level của từng món
```

Trả về dict:

```python
{"levels": list[int],        # mức t của từng món theo thứ tự gốc của P.dishes
 "value": float,             # 0 nếu không có goal
 "status": "optimal" | "incumbent_optimal" | "limit" | "infeasible",
 "time_s": float,
 "nodes_expanded": int, "nodes_generated": int, "open_max": int,
 "upper_bound": float,       # U
 "root_ub": float}
```

Trong Python, dùng `heapq` (là min-heap), nên push `(-f, -k, counter, node_id)`. Lưu nút trong các list song song (như bản JS) hoặc trong tuple; tránh tạo object nặng cho mỗi nút.

## 4. Cắt tỉa và giới hạn

- Không sinh con vượt tiền hoặc vượt gam.
- Có incumbent L (từ ABC): bỏ mọi con có `f ≤ L`.
- Giới hạn:
  - App, chế độ Tự động: 1.500.000 nút sinh ra và 1,5 giây.
  - App, chế độ A\*: 2.500.000 nút sinh ra và 3 giây.
  - App, bản nhanh dùng khi vẽ đường cong: 200.000–300.000 nút sinh ra và 150–200 ms.
  - Số nút nhân khoảng 10 lần so với bản JS vì giờ đếm nút sinh ra; thời gian vẫn là giới hạn chặn chính (`12` chốt 33).
  - Thực nghiệm: 60 giây và 3.000.000 nút.
  - **`node_limit` đếm số nút sinh ra (`nodes_generated`)**, không phải số nút mở rộng (quyết định 2026-12-15). Số nút sinh ra quyết định bộ nhớ: đo bằng bản thử Python, dữ liệu `strong` n = 40, 10 người, OPEN đã lên 1,3 triệu nút sau 20 giây. 3.000.000 nút giữ bộ nhớ khoảng 1 GB.
- Chạm giới hạn: status `'limit'`, trả cận trên U hiện có. Ở chế độ A\* thuần thì lúc này **chưa có đơn gọi**.

**Lưu ý kỹ thuật quan trọng (ghi vào báo cáo):** với A\* đúng nghĩa, incumbent L **không làm giảm số nút mở rộng**, vì các nút có f kém hơn tối ưu vốn không bao giờ được mở rộng. L chỉ làm giảm **số nút phải lưu trong OPEN**. Vì vậy khi đánh giá chế độ kết hợp, phải đo `open_max` và thời gian, không chỉ đo số nút.

## 5. Hiệu năng khi port sang Python

Điểm nóng là `UB()`: mỗi nút con duyệt danh sách bước, tốn O(NI), với NI = tổng số bước (bàn 10 người ≈ 1.400; bài n = 120, 20 người có thể > 10.000). Python chậm hơn JS khoảng 30–100 lần ở vòng lặp kiểu này.

**Bắt buộc tối ưu cận (việc P3-B2, quyết định 2026-12-15)**: bản thử Python với cận duyệt tuyến tính chỉ mở rộng khoảng 1.000–12.000 nút mỗi giây. Phương án được phép, vì **cho đúng cùng giá trị cận**:

- **Prefix theo tầng:** với mỗi tầng k, giữ danh sách bước của các món ở tầng ≥ k đã sắp theo tỉ lệ, kèm mảng cộng dồn `cumW`, `cumV` (numpy). Khi đó `bound(k, cap)` = `bisect` trên `cumW` để tìm số bước lấy trọn, cộng phần lẻ của bước kế tiếp. Chi phí mỗi lần còn O(log NI).
  - Bộ nhớ: D × NI × 4 mảng float64. Với bài lớn nhất (D = 120, NI = 20.000) khoảng 77 MB. Nếu quá lớn thì chỉ áp dụng khi D·NI < ngưỡng.
- Giữ `int` cho tiền, `float` cho điểm.
- Có thể cho `UB` của con dùng lại tầng k+1 đã tính sẵn.

Ghi rõ phương án đã dùng trong Chương 3. Số nút không đổi, chỉ thời gian đổi. KB5 so 3 kiểu cận: chỉ gam, chỉ tiền, min hai cận (xem `08-thuc-nghiem-chuong4.md`).

## 6. Kiểm thử bắt buộc

- Bàn mẫu 4 người (r = 0,6): `value == 295`, status `optimal`.
- Bàn mẫu 10 người: `value == 1089` (sai số 1e-6).
- Trùng `solve_reference` (PuLP) trên 30 bộ D1 ngẫu nhiên nhỏ.
- `root_ub ≥ value` luôn đúng. Thêm property test: với mọi nút trên đường đi tới nghiệm tối ưu, `f ≥ OPT`.
- Có incumbent L = OPT: status `incumbent_optimal`, giá trị trả về là L.
- Bài vô nghiệm (ngân sách < tiền nồi): status `infeasible`, không crash.
