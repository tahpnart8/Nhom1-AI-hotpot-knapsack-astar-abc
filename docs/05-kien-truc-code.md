# 05 – Kiến trúc code

## 1. Cấu trúc repo

```
Nhom1-AI-hotpot-knapsack-astar-abc/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── pyproject.toml            # tuỳ chọn; cấu hình pytest, ruff
├── .gitignore
├── hotpot/                   # package thuật toán (nguồn sự thật cho app + thực nghiệm)
│   ├── __init__.py
│   ├── data.py               # đọc menu/nồi/preset, dataclass Instance
│   ├── model.py              # qty, cost_of, gram_of, utility, value_of, build_problem, check_feasible
│   ├── astar.py
│   ├── abc_colony.py         # KHÔNG đặt tên abc.py
│   ├── greedy.py             # repair dùng chung + greedy baseline
│   ├── solver.py             # solve(P, mode, quick): abc | astar | auto
│   ├── whatif.py             # explain_unordered, budget_curve (docs/04 mục 5)
│   └── reference.py          # solve_reference bằng PuLP
├── experiments/
│   ├── __init__.py
│   ├── generator.py          # generate(config, seed) -> Instance
│   ├── make_datasets.py      # sinh D1–D3 ra data/instances/ (cờ --both cho D3 kiểu both)
│   ├── compute_opt.py        # OPT cho D1–D3 -> data/opt.csv
│   ├── run.py                # chạy kịch bản, ghi results/results.csv (append, resume được)
│   ├── configs/
│   │   └── scenarios.yaml    # KB1–KB6, tham số mặc định, giới hạn
│   └── analysis.ipynb        # bảng + hình + kiểm định cho Chương 4
├── app.py                    # Streamlit (chỉ UI, import từ hotpot/)
├── app_ui/                   # mỗi khối giao diện một file, hàm render(...); chủ từng file: workflow/plan/README.md mục 4
│   ├── state.py, format.py   # trạng thái st.session_state, định dạng số kiểu Việt Nam
│   ├── table.py, budget_pot.py, mode.py, menu_vote.py, order.py   # khối 1–5
│   └── encoding.py, internals.py, whatif.py, model_info.py        # khối 6–9
├── data/
│   ├── menu_demo.csv         # 34 món minh hoạ (đã có)
│   ├── broths_demo.csv       # 4 vị nồi (đã có)
│   ├── presets_demo.json     # bàn mẫu 4 và 10 người (đã có)
│   ├── menu.csv              # menu thật nhóm thu thập (chưa có)
│   ├── instances/            # bộ dữ liệu thực nghiệm (sinh ra, có thể gitignore nếu lớn)
│   └── opt.csv
├── results/                  # results.csv, log
├── reports/
│   ├── figures/              # PNG cho báo cáo
│   └── tables/               # CSV/Markdown bảng cho báo cáo
├── tests/
│   ├── fixtures/expected_demo.json   # đã có
│   ├── test_smoke.py
│   ├── test_model.py
│   ├── test_reference.py
│   ├── test_astar.py
│   ├── test_greedy.py
│   ├── test_abc.py
│   ├── test_solver.py
│   ├── test_whatif.py
│   └── test_experiments.py
├── docs/                     # bộ tài liệu này
└── reference/                # code JS tham chiếu đã kiểm chứng
```

## 2. Thư viện

`requirements.txt` đề xuất:

```
streamlit>=1.64
numpy
pandas
pulp>=3.0,<4
scipy
matplotlib
pyyaml
pytest
```

Thêm tuỳ chọn: `plotly` (biểu đồ tương tác trong app), `tqdm`, `ruff`. Python ≥ 3.10.

## 3. Cấu trúc dữ liệu

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Dish:
    id: str; name: str; cat: str
    price: int; g: float; half: bool; hp: int     # hp = 0 nếu không có nửa phần

@dataclass
class Instance:                     # một bàn ăn / một bộ dữ liệu
    dishes: list[Dish]
    appetites_g: list[float]        # sức ăn từng người
    budget: int
    pot_price: int
    votes: list[dict[str, int]]     # mỗi người: {dish_id: 0|1|2}
    r: float = 0.6
    pins: dict[str, int] = field(default_factory=dict)   # dish_id -> mức s tối thiểu
    bans: set[str] = field(default_factory=set)
    meta: dict = field(default_factory=dict)             # id, dataset, n, people, score_type, tightness, seed

@dataclass
class DishLevels:                   # một món đã vào bài toán
    dish: Dish; V: int; m: int; T: int
    c: list[int]; g: list[float]; v: list[float]
    step_c: int; step_g: float

@dataclass
class Problem:
    dishes: list[DishLevels]
    cap_money: int; cap_gram: float          # sau khi trừ nồi và ghim
    cap_money0: int; cap_gram0: float        # trước khi trừ ghim
    forced_value: float
    budget: int
    infeasible: bool
```

Quy ước `levels`: list mức **tương đối t** theo thứ tự `P.dishes`. Đổi sang mức tuyệt đối thì `s = m + t`. Có hàm tiện ích `to_order(P, levels) -> list[{id, name, s, qty, cost, grams, value}]`.

## 4. Giao diện hàm (đã thống nhất với Chương 3 và Chương 4)

```python
inst = generate(config, seed)                         # experiments/generator.py
P    = build_problem(inst, budget=None)               # hotpot/model.py
res  = astar(P, time_limit=60, node_limit=3_000_000, incumbent=None, bound="min")  # node_limit đếm nút sinh ra; bound: "min" | "gram" | "money"
why  = explain_unordered(inst, P, levels)            # hotpot/whatif.py: lý do món được thích mà chưa gọi
cur  = budget_curve(inst, mode="auto", points=15)    # hotpot/whatif.py: điểm theo ngân sách
res  = abc(P, SN=20, limit=40, MCN=150, seed=1)
res  = greedy(P)
res  = solve(P, mode="auto", quick=False)
ref  = solve_reference(P, time_limit=120)
ok   = check_feasible(inst, P, res["levels"])
```

Mọi hàm giải trả về `dict` có tối thiểu `levels, value, status, time_s`, cộng các chỉ số riêng:

- astar: `nodes_expanded, nodes_generated, open_max, upper_bound, root_ub`
- abc: `evals, scouts, history`
- `explain_unordered` trả list `{id, name, V, reason, over_money, over_gram}` cho mỗi món V > 0, lượng 0, không bị ban; `reason` là câu tiếng Việt như `docs/04` mục 5. `budget_curve` trả list `{budget, value, status}` theo cách chọn mức ở `docs/04` mục 5, dùng `solve(mode, quick=True)`.

Đo `time_s` bằng `time.perf_counter()`. Bộ nhớ đỉnh đo bằng `tracemalloc` ở **tầng thực nghiệm**, không đo trong hàm giải, vì tracemalloc làm chậm.

## 5. Test

- `test_model.py`: bảng ví dụ Ba chỉ bò (01, mục 3); u(q) tại 0,5 / 1 / 1,5 / 2 / 2,5; S_d = 31 cho Ba chỉ bò ở bàn 10 người; ghim và ban; bài vô nghiệm.
- `test_astar.py`: 295 / 1.089; trùng PuLP trên bài ngẫu nhiên nhỏ; incumbent; giới hạn nút.
- `test_abc.py`: hợp lệ, tái lập theo seed, ≥ 95% tối ưu trên bàn mẫu, history không giảm.
- `test_solver.py`: 3 kết cục của auto (ép kết cục `bound` bằng `node_limit` rất nhỏ).
- `test_reference.py`: PuLP ra 295 / 1.089.
- Kết quả chuẩn: `tests/fixtures/expected_demo.json`.

## 6. Quy ước code

- Tên biến và hàm: tiếng Anh không dấu. Comment và docstring: tiếng Việt ngắn.
- Chuỗi hiển thị trong app: tiếng Việt có dấu. Định dạng số kiểu Việt Nam: 1.089 và 2,5.
- Không dùng biến toàn cục cho trạng thái. App dùng `st.session_state`.
- Thuật toán không được import streamlit.
- Commit nhỏ. Mỗi việc (mã như `P3-B1` trong `workflow/plan/README.md`) là một issue, một nhánh, một PR (`HUONG-DAN.md`).

`.gitignore` gợi ý: `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `results/*.csv` (nếu lớn; nhưng **giữ bản results.csv cuối cùng** dùng cho báo cáo), `data/instances/` (nếu tái sinh được từ seed).
