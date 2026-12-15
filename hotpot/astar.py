"""A* cho bài cái túi lẩu. Đặc tả: docs/02-thuat-toan-astar.md. Port hàm astar() của bản JS."""

from __future__ import annotations

from collections.abc import Callable

from hotpot.model import Problem

_BOUNDS = ("min", "gram", "money")


def _check_bound(bound: str) -> None:
    if bound not in _BOUNDS:
        raise ValueError("bound phải là 'min', 'gram' hoặc 'money'")


def _frac_linear(ks: list[int], vs: list[float], ws: list[float], k: int, cap: float) -> float:
    """Cận Fractional knapsack trên các bước của món ở tầng >= k (JS dòng 292).

    So `ws[i] <= cap` không cộng dung sai, đúng bản JS.
    """
    s = 0.0
    for i in range(len(ks)):
        if ks[i] < k:
            continue
        w = ws[i]
        if w <= cap:
            cap -= w
            s += vs[i]
        else:
            s += vs[i] * cap / w
            break
    return s


def _prepare(P: Problem, bound: str) -> tuple[list[int], Callable[[int, float, float], float]]:
    """Thứ tự xét món và hàm cận ub(k, rm, rg), dùng chung cho astar và root_upper_bound.

    Thứ tự: hiệu quả bước đầu giảm dần, hoà giữ thứ tự gốc (sorted ổn định như JS dòng 285).
    """
    D = len(P.dishes)
    cm, cg = max(P.cap_money, 1), max(P.cap_gram, 1)
    eff = [x.v[1] / (x.c[1] / cm + x.g[1] / cg) if x.T > 0 else 0.0 for x in P.dishes]
    order = sorted(range(D), key=lambda i: -eff[i])
    pos = [0] * D
    for k, i in enumerate(order):
        pos[i] = k

    # bước tăng theo thứ tự gốc; trọng số là step_g / step_c rẻ nhất để cận admissible (docs/02 mục 2)
    steps = [
        (pos[i], x.v[t] - x.v[t - 1], x.step_g, x.step_c)
        for i, x in enumerate(P.dishes)
        for t in range(1, x.T + 1)
    ]
    by_g = sorted(steps, key=lambda s: -(s[1] / s[2]))
    by_c = sorted(steps, key=lambda s: -(s[1] / s[3]))
    kG, vG, wG = [s[0] for s in by_g], [s[1] for s in by_g], [s[2] for s in by_g]
    kC, vC, wC = [s[0] for s in by_c], [s[1] for s in by_c], [float(s[3]) for s in by_c]

    if bound == "gram":
        def ub(k: int, rm: float, rg: float) -> float:
            return _frac_linear(kG, vG, wG, k, rg)
    elif bound == "money":
        def ub(k: int, rm: float, rg: float) -> float:
            return _frac_linear(kC, vC, wC, k, rm)
    else:
        def ub(k: int, rm: float, rg: float) -> float:
            return min(_frac_linear(kG, vG, wG, k, rg), _frac_linear(kC, vC, wC, k, rm))
    return order, ub


def astar(
    P: Problem,
    time_limit: float = 60,
    node_limit: int = 3_000_000,  # đếm nút sinh ra (docs/02 mục 4)
    incumbent: float | None = None,
    bound: str = "min",  # "min" | "gram" | "money"
) -> dict:
    """Trả dict: levels, value, status, time_s, nodes_expanded, nodes_generated, open_max,
    upper_bound, root_ub (docs/02 mục 3)."""
    raise NotImplementedError


def root_upper_bound(P: Problem, bound: str = "min") -> float:
    """Chỉ tính cận gốc UB, không tìm kiếm (dùng cho chế độ abc của solver)."""
    _check_bound(bound)
    _, ub = _prepare(P, bound)
    return ub(0, P.cap_money, P.cap_gram)
