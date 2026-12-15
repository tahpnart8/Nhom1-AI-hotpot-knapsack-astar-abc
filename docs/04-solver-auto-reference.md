# 04 – Chế độ giải, chứng nhận chất lượng, solver chuẩn và tham lam

## 1. `solve(P, mode, quick=False)`: ba chế độ của app

Code tham chiếu: hàm `solve` trong `reference/demo_chot_mon_lau.html`.

| mode | Làm gì | status trả về |
|---|---|---|
| `"abc"` | Chạy ABC (MCN = 60 nếu `quick`, ngược lại 150), rồi lấy `root_ub` của A\* (chỉ tính cận, không tìm kiếm) | `"proved"` nếu `value ≥ root_ub − 1e-6`, ngược lại `"bound_root"` |
| `"astar"` | A\* với giới hạn (quick: 300.000 nút sinh ra / 0,2 s; thường: 2.500.000 / 3 s) | `"proved"` nếu optimal; `"astar_limit"` nếu chạm giới hạn (chưa có đơn) |
| `"auto"` | ABC trước, cho đơn có điểm L. Sau đó A\* với `incumbent = L` (quick: 200.000 / 0,15 s; thường: 1.500.000 / 1,5 s) | xem 3 kết cục bên dưới |

Ba kết cục của `"auto"`:

1. A\* tìm được đơn tốt hơn L: đơn đó là tối ưu → `"proved"`, U = value.
2. A\* duyệt hết OPEN mà không vượt được L (`incumbent_optimal`): đơn của ABC được chứng minh tối ưu → `"proved"`, U = L.
3. A\* chạm giới hạn: giữ đơn của ABC → `"bound"`, kèm U. App báo "đạt ít nhất L/U mức tốt nhất".

Lưu ý: U là f lớn nhất còn trong OPEN, nên không đơn gọi nào vượt được U.

**Tỉ lệ hiển thị** = (value + forced) / (U + forced). Có cộng phần điểm đã ghim ở cả tử và mẫu, đúng như demo.

Thông điệp chứng nhận trong app:

- `proved`: "Đã chứng minh: đây là đơn gọi được tổng điểm cao nhất với ngân sách và sức ăn này."
- `bound`: "Đạt ít nhất x% mức tốt nhất có thể. A\* chưa duyệt hết cây trong thời gian cho phép, nhưng đã có cận trên để chứng nhận."
- `bound_root`: "ABC không tự chứng minh được là tốt nhất. So với cận trên lạc quan, đơn này đạt ít nhất x%."
- `astar_limit`: "A\* dừng ở giới hạn sau N nút sinh ra mà chưa tìm xong. Đây là lý do cần ABC: hãy chọn chế độ Tự động."

Điểm cần nhấn khi bảo vệ: ABC một mình không biết mình cách tối ưu bao xa; A\* một mình có thể chưa kịp ra đơn. Ghép lại thì **luôn có đơn ngay và luôn biết đơn tốt đến đâu**.

## 2. Solver chuẩn `solve_reference(P)`: PuLP / CBC

Chỉ dùng làm **thước đo** (OPT cho thực nghiệm, test tính đúng của A\*). Đây **không phải** thuật toán được đánh giá.

Mô hình: mỗi món d và mỗi mức t có một biến nhị phân `y[d,t]`, và mỗi món chọn đúng một mức.

```python
import pulp

def solve_reference(P, time_limit=120):
    prob = pulp.LpProblem("hotpot", pulp.LpMaximize)
    y = {(i, t): pulp.LpVariable(f"y_{i}_{t}", cat="Binary")
         for i, x in enumerate(P.dishes) for t in range(x.T + 1)}
    prob += pulp.lpSum(x.v[t] * y[i, t] for i, x in enumerate(P.dishes) for t in range(x.T + 1))
    for i, x in enumerate(P.dishes):
        prob += pulp.lpSum(y[i, t] for t in range(x.T + 1)) == 1
    prob += pulp.lpSum(x.c[t] * y[i, t] for i, x in enumerate(P.dishes) for t in range(x.T + 1)) <= P.cap_money
    prob += pulp.lpSum(x.g[t] * y[i, t] for i, x in enumerate(P.dishes) for t in range(x.T + 1)) <= P.cap_gram
    status = prob.solve(pulp.PULP_CBC_CMD(msg=False, timeLimit=time_limit))
    levels = [next(t for t in range(x.T + 1) if y[i, t].value() > 0.5) for i, x in enumerate(P.dishes)]
    return {"levels": levels, "value": pulp.value(prob.objective),
            "status": pulp.LpStatus[status]}   # "Optimal" hoặc khác
```

- Bài 10 người có khoảng 1.400 biến nhị phân; CBC giải trong vài giây.
- Với bài lớn (n = 120, 20 người), số biến có thể lên vài chục nghìn. Đặt `timeLimit`. Nếu solver không chứng minh được tối ưu, ghi status kèm cận tốt nhất, và **đánh dấu bộ đó trong `opt.csv`** (cột `opt_proven = False`).
- Kiểm chéo: với bài nhỏ, tối ưu của PuLP phải bằng A\*. Nếu khác, có lỗi ở một trong hai, phải tìm ra trước khi chạy thực nghiệm.
- **Đã chốt PuLP** (2026-12-15). Đo bằng bản thử: bài lớn nhất (n = 120, 20 người, 7.160 biến) giải trong 1,5 s; bài `strong` khó nhất trong 10 s. Tính OPT cho cả 270 bộ D1–D3 chỉ mất vài phút.

## 3. Tham lam đối chứng `greedy(P)`

`levels = repair([0]*D)` (hàm repair của ABC): lặp lại việc thêm một bước có tỉ lệ điểm / tài nguyên chuẩn hoá tốt nhất còn vừa. Chạy một lần, rất nhanh, xác định.

Dùng làm baseline trong 4.3: ABC có hơn tham lam một cách có ý nghĩa thống kê không. Pilot JS (n = 10–40, 6 người) cho thấy ABC hơn tham lam ở 11/12 bộ, Wilcoxon p ≈ 0,003. **Số này chỉ để minh hoạ, không báo cáo.**

## 4. Kiểm tra hợp lệ độc lập `check_feasible`

Tính lại tiền và gam **từ dữ liệu món gốc** (không dùng mảng c, g đã tính sẵn), cộng phần ghim và tiền nồi, rồi so với B và tổng sức ăn. Hàm này chạy trên mọi nghiệm trước khi ghi `results.csv`. Nếu sai thì ghi `status = "INFEASIBLE"` và báo lỗi to.

## 5. Tính năng phụ trong app dựa trên solver

- **Lý do "chưa gọi":** với mỗi món được thích nhưng lượng = 0 và không bị ban, thử thêm bước nhỏ nhất (nửa phần, hoặc 1 phần nếu món không có nửa phần) vào đơn hiện tại, rồi báo phần bị vượt, ví dụ "vượt tiền 105.000 đ, quá sức ăn 65 g". Nếu vẫn vừa thì lý do là "làm giảm tổng điểm vì phải bớt món khác đáng giá hơn".
- **Đường cong ngân sách:**
  - Chạy `solve(mode="auto", quick=True)` với khoảng 15 mức ngân sách.
  - Bước = max(50.000, round(0,1·B / 50.000)·50.000).
  - Mức đầu = max(tiền nồi + bước, round(0,4·B / bước)·bước). Mức cuối là 1,8·B.
  - Vẽ tổng điểm theo ngân sách, đánh dấu ngân sách hiện tại. Đoạn đường cong phẳng là lúc sức ăn đang chặn chứ không phải tiền.
- **So sánh 3 chế độ:** chạy cả 3 trên cùng bài; bảng gồm chế độ, điểm, thời gian, số nút A\*, kết luận.
