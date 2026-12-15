# 03 – Thuật toán ABC (Artificial Bee Colony) số nguyên

Code tham chiếu: hàm `abc(P, opt)` trong `reference/demo_chot_mon_lau.html`. Port sang `hotpot/abc_colony.py` (**không đặt tên `abc.py`**).

Nền lý thuyết: ABC của Karaboga (2005). Đây cũng là nội dung seminar trước đó của nhóm, khi nhóm làm bài 3 kho. Bài này vẫn giữ đúng ba pha (ong thợ, ong quan sát, ong trinh sát) và công thức lân cận (2.2), chỉ đổi mã hoá sang vector số nguyên.

## 1. Mã hoá

- Mỗi **nguồn thức ăn** là một đơn gọi: vector nguyên `s = (t_1, …, t_D)`, với `t_d ∈ [0, T_d]` là mức tương đối sau khi đã trừ ghim.
- **Fitness = tổng điểm** `Σ v_d[t_d]`. Không dùng 1/(1+f), vì đây là bài cực đại và mọi nguồn đều hợp lệ sau khi sửa. Cách này cũng tránh lỗi fitness mất áp lực chọn lọc mà nhóm từng gặp ở seminar.
- Mỗi lần gọi hàm tính điểm thì `evals += 1`.

## 2. Sửa nghiệm (repair), dùng chung cho cả tham lam

Đặt `ratio(dv, dc, dg) = dv / (dc/capM + dg/capG + 1e-12)`, với `capM` và `capG` lấy `max(·, 1)`.

```
def repair(s):
    um, ug = tổng tiền, tổng gam của s
    # 1) bớt: khi còn vượt, bớt 1 mức ở món có bước cuối kém đáng giá nhất
    while um > capM + 1e-9 or ug > capG + 1e-9:
        i = argmin over {i: s[i] > 0} của ratio(v[s]-v[s-1], c[s]-c[s-1], g[s]-g[s-1])
        if không có i: break
        s[i] -= 1; cập nhật um, ug
    # 2) thêm: lặp lại việc thêm 1 mức đáng giá nhất còn vừa
    while True:
        i = argmax over {i: s[i] < T_i và thêm vẫn vừa} của ratio(v[s+1]-v[s], c[s+1]-c[s], g[s+1]-g[s])
        if không có i: break
        s[i] += 1; cập nhật um, ug
    return s
```

Nhờ vậy mọi nguồn luôn hợp lệ và "đầy". Hàm tham lam đối chứng chính là `repair([0]*D)`.

## 3. Thuật toán

Tham số mặc định: **SN = 20** (số nguồn = số ong thợ = số ong quan sát), **limit = 40**, **MCN = 150** vòng.

Bộ sinh số ngẫu nhiên: bản JS dùng `mulberry32(seed)`. Bản Python dùng `random.Random(seed)` hoặc `numpy.random.default_rng(seed)`. Không cần trùng từng số với JS, nhưng phải tái lập được theo seed.

```
khởi tạo SN nguồn: s[d] = floor(rng()*rng()*(T_d+1))  # thiên về lượng nhỏ
                   rồi repair; tính fitness; trial = 0
best = nguồn tốt nhất; hist = [best_value]

def step(i):                       # dùng cho cả ong thợ và ong quan sát
    k = nguồn bạn ngẫu nhiên, k != i
    j = món ngẫu nhiên; phi = uniform(-1, 1)
    y = copy(S[i])
    nv = round(y[j] + phi * (y[j] - S[k][j]))          # công thức (2.2)
    if nv == y[j]: nv += +1 hoặc -1 (xác suất 0,5)      # bảo đảm có thay đổi
    y[j] = clip(nv, 0, T_j)
    repair(y); fy = fitness(y)
    if fy > F[i] + 1e-9: S[i] = y; F[i] = fy; trial[i] = 0   # chọn tham lam
    else: trial[i] += 1

for cyc in range(MCN):
    # pha ong thợ
    for i in range(SN): step(i)
    # pha ong quan sát: xác suất theo fitness, đi vòng tròn qua các nguồn
    mx = max(F); p_i = 0.1 + 0.9 * F[i] / mx
    i = 0; t = 0
    while t < SN:
        if rng() < p_i: t += 1; step(i)
        i = (i + 1) % SN
    # ghi nhớ nghiệm tốt nhất
    cập nhật best
    # pha ong trinh sát: chỉ nguồn có trial lớn nhất, nếu vượt limit
    s* = argmax trial
    if trial[s*] > limit: S[s*] = nguồn ngẫu nhiên mới (đã repair); trial = 0; scouts += 1
    hist.append(best_value)
```

Trả về dict:

```python
{"levels": list[int], "value": float, "status": "feasible",
 "time_s": float, "evals": int, "scouts": int,
 "history": list[float]}     # best theo vòng, dài MCN + 1
```

Số lần đánh giá xấp xỉ SN + MCN·2·SN + số lần trinh sát ≈ 6.000–6.100 với tham số mặc định.

## 4. Ghi chú thiết kế

- Phép làm tròn và kẹp biến công thức liên tục (2.2) thành phép dịch số nguyên. Khi `y[j] == S[k][j]`, (2.2) không đổi gì, nên phải ±1 để vẫn khám phá được.
- Chỉ đổi **một chiều j** mỗi bước, đúng như ABC gốc.
- Repair làm bước lân cận thực chất là "đổi một món rồi cân bằng lại đơn". Cần ghi rõ điều này trong Chương 3, vì nó làm ABC mạnh hơn ABC thuần.
- ABC không tự biết mình cách tối ưu bao xa. Muốn biết thì cần cận trên từ A\*: chế độ "Nhanh" của app so với `root_ub`; chế độ "Tự động" dùng A\* (xem `04-solver-auto-reference.md`).
- Số đo trên bàn mẫu (bản JS, seed 7): 53–80 lần trinh sát mỗi lần chạy với limit = 40, tức ong trinh sát **có** kích hoạt. KB4 đo đầy đủ theo limit; thực nghiệm phải đếm `scouts` (`12` chốt 58).

## 5. Kiểm thử bắt buộc

- Mọi nghiệm trả về đều qua `check_feasible`.
- Cùng seed thì cùng kết quả.
- Bàn mẫu 4 và 10 người: điểm ≥ 95% tối ưu với ít nhất 28/30 seed (demo đạt 292/295 và 1.074,6/1.089).
- Trên D1: tỉ lệ đạt tối ưu được báo cáo. Đây là con số đo được, không phải ngưỡng pass hay fail; ngưỡng pass là gap trung bình ≤ 2%.
- `len(history) == MCN + 1`, và `history` không giảm.
