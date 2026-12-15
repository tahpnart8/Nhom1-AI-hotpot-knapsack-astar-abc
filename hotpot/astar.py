"""A* cho bài cái túi lẩu. Đặc tả: docs/02-thuat-toan-astar.md. Port hàm astar() của bản JS."""

from __future__ import annotations

import heapq
import itertools
import math
import time
from array import array
from bisect import bisect_right
from collections.abc import Callable

import numpy as np

from hotpot.model import EPS, Problem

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


# bảng cộng dồn một tầng: (cw, cv, ix), len(cw) == len(cv) == len(ix) + 1
_Table = tuple[array, array, array]


def _build_prefix(ks: list[int], vs: list[float], ws: list[float], n_tiers: int) -> list[_Table]:
    """Bảng cộng dồn cho các tầng k = 0..n_tiers-1 (docs/02 mục 5).

    Tầng k giữ các bước có ks[i] >= k, LỌC chứ không sắp lại để thứ tự (kể cả các bước hoà tỉ lệ)
    giống danh sách đã sắp. np.cumsum cộng tuần tự từ trái sang nên trùng từng bit với vòng tuyến tính.
    """
    K = np.asarray(ks, dtype=np.int64)
    V = np.asarray(vs, dtype=np.float64)
    W = np.asarray(ws, dtype=np.float64)
    tables: list[_Table] = []
    for k in range(n_tiers):
        ix = np.nonzero(K >= k)[0]
        cw = np.concatenate(([0.0], np.cumsum(W[ix])))
        cv = np.concatenate(([0.0], np.cumsum(V[ix])))
        # đổi sang array.array: chỉ số vào mảng numpy trả np.float64, chậm trong vòng nóng
        tables.append((
            array("d", cw.tobytes()),
            array("d", cv.tobytes()),
            array("q", ix.astype(np.int64).tobytes()),
        ))
    return tables


def _frac_prefix(table: _Table, vs: list[float], ws: list[float], cap: float) -> float:
    """Cùng giá trị _frac_linear nhưng tra bằng bisect trên bảng cộng dồn: O(log NI)."""
    cw, cv, ix = table
    j = bisect_right(cw, cap) - 1  # số bước lấy trọn: cw[j] <= cap < cw[j+1]
    if j < 0:  # cap âm cỡ -1e-9: bản tuyến tính vẫn lấy phần lẻ (âm) của bước đầu
        j = 0
    s = cv[j]
    if j < len(ix):  # còn bước kế tiếp: lấy phần lẻ (cap - cw[j]) / w
        i = ix[j]
        s += vs[i] * (cap - cw[j]) / ws[i]
    return s


_Steps = tuple[list[int], list[float], list[float]]  # (tầng, điểm tăng, trọng số) đã sắp theo tỉ lệ


def _step_lists(P: Problem) -> tuple[list[int], _Steps, _Steps]:
    """Thứ tự xét món và danh sách bước theo gam (by_g) và theo tiền (by_c).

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
    g_steps = ([s[0] for s in by_g], [s[1] for s in by_g], [s[2] for s in by_g])
    c_steps = ([s[0] for s in by_c], [s[1] for s in by_c], [float(s[3]) for s in by_c])
    return order, g_steps, c_steps


_TierBound = Callable[[float, float], float]  # (rm, rg) -> cận của một tầng
_PREFIX_LIMIT = 5_000_000  # D x NI tối đa để dựng bảng cộng dồn (khoảng 160 MB, chốt 37)


def _linear_bounds(bound: str, g_steps: _Steps, c_steps: _Steps) -> Callable[[int], _TierBound]:
    """Đường dự phòng khi bảng quá lớn: cận tuyến tính _frac_linear, cùng giá trị với prefix."""
    kG, vG, wG = g_steps
    kC, vC, wC = c_steps

    def at(k: int) -> _TierBound:
        if bound == "gram":
            return lambda rm, rg: _frac_linear(kG, vG, wG, k, rg)
        if bound == "money":
            return lambda rm, rg: _frac_linear(kC, vC, wC, k, rm)
        return lambda rm, rg: min(_frac_linear(kG, vG, wG, k, rg), _frac_linear(kC, vC, wC, k, rm))

    return at


def _prepare(
    P: Problem, bound: str, n_tiers: int | None = None
) -> tuple[list[int], Callable[[int], _TierBound]]:
    """Thứ tự xét món và hàm at(k) trả cận ub(rm, rg) của tầng k, dùng chung cho astar và root_upper_bound.

    Chỉ dựng bảng cho tài nguyên mà `bound` cần, và chỉ n_tiers tầng đầu (mặc định D + 1).
    """
    order, (kG, vG, wG), (kC, vC, wC) = _step_lists(P)
    if n_tiers is None:
        n_tiers = len(P.dishes) + 1
    # chốt 37: bảng có D x NI phần tử mỗi tài nguyên; quá ngưỡng thì quay về cận tuyến tính (cùng giá trị)
    if (n_tiers - 1) * len(kG) > _PREFIX_LIMIT:
        return order, _linear_bounds(bound, (kG, vG, wG), (kC, vC, wC))
    tG = _build_prefix(kG, vG, wG, n_tiers) if bound != "money" else []
    tC = _build_prefix(kC, vC, wC, n_tiers) if bound != "gram" else []

    def at(k: int) -> _TierBound:
        if bound == "gram":
            t = tG[k]
            return lambda rm, rg: _frac_prefix(t, vG, wG, rg)
        if bound == "money":
            t = tC[k]
            return lambda rm, rg: _frac_prefix(t, vC, wC, rm)
        tg, tc = tG[k], tC[k]

        def both(rm: float, rg: float) -> float:
            a, b = _frac_prefix(tg, vG, wG, rg), _frac_prefix(tc, vC, wC, rm)
            return a if a < b else b

        return both

    return order, at


def _result(
    levels: list[int], value: float, status: str, t0: float, expanded: int,
    generated: int, open_max: int, upper_bound: float, root_ub: float,
) -> dict:
    return {
        "levels": levels,
        "value": value,
        "status": status,
        "time_s": time.perf_counter() - t0,
        "nodes_expanded": expanded,
        "nodes_generated": generated,
        "open_max": open_max,
        "upper_bound": upper_bound,
        "root_ub": root_ub,
    }


def astar(
    P: Problem,
    time_limit: float = 60,
    node_limit: int = 3_000_000,  # đếm nút sinh ra (docs/02 mục 4)
    incumbent: float | None = None,
    bound: str = "min",  # "min" | "gram" | "money"
) -> dict:
    """Trả dict: levels, value, status, time_s, nodes_expanded, nodes_generated, open_max,
    upper_bound, root_ub (docs/02 mục 3)."""
    _check_bound(bound)
    t0 = time.perf_counter()
    D = len(P.dishes)
    L = -math.inf if incumbent is None else float(incumbent)  # điểm của đơn đã biết (từ ABC)
    if P.infeasible:  # JS dòng 282; chốt 13: levels = [], value = 0
        return _result([], 0.0, "infeasible", t0, 0, 0, 0, 0.0, 0.0)
    order, bound_at = _prepare(P, bound)
    dishes = P.dishes

    # nút lưu trong list song song như JS; gốc luôn được tạo (id 0)
    K, VAL, RM, RG, PAR, LV = [0], [0.0], [P.cap_money], [P.cap_gram], [-1], [0]
    root_ub = bound_at(0)(P.cap_money, P.cap_gram)
    heap: list[tuple[float, int, int, int]] = []
    counter = itertools.count()
    push, pop = heapq.heappush, heapq.heappop
    # khoá (-f, -k, counter, id): heapq là min-heap, lấy f lớn nhất, hoà f thì nút sâu hơn
    if root_ub > L + EPS:
        push(heap, (-root_ub, 0, next(counter), 0))
    expanded, open_max, goal = 0, len(heap), -1

    while True:
        if not heap:
            status = "incumbent_optimal" if L > -math.inf else "infeasible"
            U = L
            break
        # đếm nút sinh ra len(K), không phải nút mở rộng như JS dòng 305 (chốt 14); giờ kiểm mỗi 512 nút
        if len(K) >= node_limit or (expanded % 512 == 0 and time.perf_counter() - t0 > time_limit):
            status = "limit"
            U = max(L, -heap[0][0])
            break
        _, _, _, nid = pop(heap)
        k = K[nid]
        if k == D:
            status, goal, U = "optimal", nid, VAL[nid]
            break
        expanded += 1
        x = dishes[order[k]]
        rm, rg, val = RM[nid], RG[nid], VAL[nid]
        c, g, v = x.c, x.g, x.v
        ub = bound_at(k + 1)  # mọi con ở tầng k + 1: lấy bảng một lần cho cả vòng t
        for t in range(x.T + 1):
            nm, ng = rm - c[t], rg - g[t]
            if nm < -EPS or ng < -EPS:
                break  # c, g tăng theo t nên các mức sau cũng vượt
            nv = val + v[t]
            f = nv + ub(nm, ng)
            if f > L + EPS:
                cid = len(K)
                K.append(k + 1)
                VAL.append(nv)
                RM.append(nm)
                RG.append(ng)
                PAR.append(nid)
                LV.append(t)
                push(heap, (-f, -(k + 1), next(counter), cid))
        if len(heap) > open_max:
            open_max = len(heap)

    if status == "incumbent_optimal":
        # chốt 12: A* không tự có đơn, đơn là của nguồn incumbent
        return _result([], L, status, t0, expanded, len(K), open_max, U, root_ub)
    levels = [0] * D
    nid = goal
    while nid > 0:  # truy vết về gốc (JS dòng 313); goal = -1 thì bỏ qua
        levels[order[K[nid] - 1]] = LV[nid]
        nid = PAR[nid]
    value = VAL[goal] if goal >= 0 else 0.0
    return _result(levels, value, status, t0, expanded, len(K), open_max, U, root_ub)


def root_upper_bound(P: Problem, bound: str = "min") -> float:
    """Chỉ tính cận gốc UB, không tìm kiếm (dùng cho chế độ abc của solver)."""
    _check_bound(bound)
    if P.infeasible:  # JS kiểm vô nghiệm (dòng 282) trước boundOnly (dòng 300)
        return 0.0
    _, bound_at = _prepare(P, bound, n_tiers=1)  # chỉ cần tầng 0
    return bound_at(0)(P.cap_money, P.cap_gram)
