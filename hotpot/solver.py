"""Ba chế độ giải của app: abc | astar | auto. Đặc tả: docs/04-solver-auto-reference.md mục 1."""

from __future__ import annotations

import time

from hotpot.abc_colony import abc
from hotpot.astar import astar, root_upper_bound
from hotpot.greedy import greedy
from hotpot.model import Problem

EPS_PROVED = 1e-6
ABC_SEED = 1  # chốt 34: app chạy lại cho cùng kết quả
# (time_limit giây, node_limit nút sinh ra) theo chốt 33: (thường, quick)
ASTAR_LIMITS = {"astar": ((3.0, 2_500_000), (0.2, 300_000)), "auto": ((1.5, 1_500_000), (0.15, 200_000))}


def _limits(mode: str, quick: bool) -> dict:
    time_limit, node_limit = ASTAR_LIMITS[mode][1 if quick else 0]
    return {"time_limit": time_limit, "node_limit": node_limit}


def _run_abc(P: Problem, quick: bool) -> dict:
    return abc(P, MCN=60 if quick else 150, seed=ABC_SEED)


def _ratio(P: Problem, value: float, U: float) -> float:
    # JS dòng 419, bẫy 4: điều kiện là U > 0 (không phải U + forced > 0), chặn trên 1
    return min(1.0, (value + P.forced_value) / (U + P.forced_value)) if U > 0 else 1.0


def _result(P: Problem, mode: str, levels: list[int], value: float, status: str, U: float,
            time_s: float, abc_res: dict | None, astar_res: dict | None) -> dict:
    # tỉ lệ hiển thị cộng cả phần ghim ở tử và mẫu (docs/04 mục 1)
    # astar_limit: chưa có đơn nên không có tỉ lệ (None)
    ratio = None if status in ("astar_limit", "infeasible") else _ratio(P, value, U)
    return {"levels": levels, "value": value, "status": status, "time_s": time_s, "U": U,
            "ratio": ratio, "mode": mode, "forced_value": P.forced_value,
            "abc": abc_res, "astar": astar_res}


def _solve_abc(P: Problem, quick: bool) -> dict:
    res = _run_abc(P, quick)
    ub = root_upper_bound(P)
    status = "proved" if res["value"] >= ub - EPS_PROVED else "bound_root"
    return _result(P, "abc", res["levels"], res["value"], status, ub, res["time_s"], res, None)


def _solve_astar(P: Problem, quick: bool) -> dict:
    res = astar(P, **_limits("astar", quick))
    status = "proved" if res["status"] == "optimal" else "astar_limit"
    return _result(P, "astar", res["levels"], res["value"], status, res["upper_bound"],
                   res["time_s"], None, res)


def _solve_auto(P: Problem, quick: bool) -> dict:
    ab = _run_abc(P, quick)
    L = ab["value"]
    st = astar(P, incumbent=L, **_limits("auto", quick))
    t = ab["time_s"] + st["time_s"]
    if st["status"] == "optimal":  # A* tìm được đơn tốt hơn L: đơn đó tối ưu
        return _result(P, "auto", st["levels"], st["value"], "proved", st["value"], t, ab, st)
    # incumbent_optimal: chốt 12, A* trả levels = [] nên lấy đơn của ABC; limit: giữ đơn ABC kèm cận
    proved = st["status"] == "incumbent_optimal"
    U = L if proved else st["upper_bound"]
    return _result(P, "auto", ab["levels"], L, "proved" if proved else "bound", U, t, ab, st)


def solve_greedy_auto(P: Problem, quick: bool = False) -> dict:
    """Chỉ cho thực nghiệm KB7 (đối chứng): như chế độ Tự động nhưng mốc L lấy từ tham lam thay cho ABC.

    Cùng giới hạn A* với chế độ Tự động; app không dùng hàm này. Kết quả tham lam nằm ở khoá "abc".
    """
    t0 = time.perf_counter()
    if P.infeasible:
        return _result(P, "greedy_auto", [], 0.0, "infeasible", 0.0, time.perf_counter() - t0, None, None)
    gr = greedy(P)
    L = gr["value"]
    st = astar(P, incumbent=L, **_limits("auto", quick))
    t = gr["time_s"] + st["time_s"]
    if st["status"] == "optimal":
        return _result(P, "greedy_auto", st["levels"], st["value"], "proved", st["value"], t, gr, st)
    proved = st["status"] == "incumbent_optimal"
    U = L if proved else st["upper_bound"]
    return _result(P, "greedy_auto", gr["levels"], L, "proved" if proved else "bound", U, t, gr, st)


def solve(P: Problem, mode: str = "auto", quick: bool = False) -> dict:
    """status: proved | bound | bound_root | astar_limit | infeasible, kèm U (docs/04 mục 1)."""
    if mode not in ("abc", "astar", "auto"):
        raise ValueError(f"mode phải là abc | astar | auto, nhận {mode!r}")
    t0 = time.perf_counter()
    if P.infeasible:  # chốt 36: không chạy ABC hay A* trên bài vô nghiệm
        return _result(P, mode, [], 0.0, "infeasible", 0.0, time.perf_counter() - t0, None, None)
    if mode == "abc":
        return _solve_abc(P, quick)
    if mode == "astar":
        return _solve_astar(P, quick)
    return _solve_auto(P, quick)
