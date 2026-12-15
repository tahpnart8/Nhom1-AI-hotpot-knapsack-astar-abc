"""Solver chuẩn PuLP/CBC, chỉ làm thước đo OPT. Đặc tả: docs/04-solver-auto-reference.md mục 2.

Viết theo PuLP 3.x (PULP_CBC_CMD, sol_status). PuLP 4.x đổi API và bỏ CBC, nên cần cài pulp < 4.
"""

from __future__ import annotations

import time

import pulp

from hotpot.model import Problem


def _build_model(P: Problem) -> tuple[pulp.LpProblem, dict[tuple[int, int], pulp.LpVariable]]:
    """Mô hình docs/04 mục 2: biến nhị phân y[i, t] = 1 nếu món i chọn mức tương đối t."""
    prob = pulp.LpProblem("hotpot", pulp.LpMaximize)
    slots = [(i, t) for i, x in enumerate(P.dishes) for t in range(x.T + 1)]
    # Tên biến theo chỉ số, không dùng dish.id vì id có thể chứa ký tự PuLP tự thay thế
    y = {(i, t): pulp.LpVariable(f"y_{i}_{t}", cat="Binary") for i, t in slots}
    prob += pulp.lpSum(P.dishes[i].v[t] * y[i, t] for i, t in slots)
    for i, x in enumerate(P.dishes):
        prob += pulp.lpSum(y[i, t] for t in range(x.T + 1)) == 1  # mỗi món đúng một mức
    prob += pulp.lpSum(P.dishes[i].c[t] * y[i, t] for i, t in slots) <= P.cap_money
    prob += pulp.lpSum(P.dishes[i].g[t] * y[i, t] for i, t in slots) <= P.cap_gram
    return prob, y


def _pick_levels(P: Problem, y: dict[tuple[int, int], pulp.LpVariable]) -> list[int]:
    """Mức có y gần 1 nhất của từng món; y.value() có thể là None nên đổi về 0."""
    levels: list[int] = []
    for i, x in enumerate(P.dishes):
        levels.append(max(range(x.T + 1), key=lambda t, i=i: y[i, t].value() or 0.0))
    return levels


def _status_of(sol_status: int, lp_status: int) -> tuple[str, bool]:
    """Đổi mã của CBC thành (status, proven) theo docs/12 chốt 68, 69.

    LpStatus báo "Optimal" cả khi chạm timeLimit mà chưa chứng minh, nên chỉ tin sol_status:
    proven khi sol_status == 1. Vô nghiệm đặt tường minh là "Infeasible".
    """
    if sol_status == pulp.LpSolutionOptimal:
        return "Optimal", True
    if lp_status == pulp.LpStatusInfeasible:
        return "Infeasible", False
    return pulp.LpSolution.get(sol_status, "Unknown"), False


def _result(levels: list[int], value: float, status: str, proven: bool, t0: float) -> dict:
    return {
        "levels": levels,
        "value": value,
        "status": status,
        "proven": proven,
        "time_s": time.perf_counter() - t0,
    }


def solve_reference(P: Problem, time_limit: float = 120) -> dict:
    """Trả dict: levels, value, status ("Optimal" hoặc khác), proven, time_s (docs/12 chốt 68, 69).

    levels là mức tương đối theo thứ tự P.dishes, [] nếu không có nghiệm; value không gồm P.forced_value.
    """
    t0 = time.perf_counter()
    if P.infeasible:  # trả sớm: CBC cũng báo Infeasible và mọi y bằng 0
        return _result([], 0.0, "Infeasible", False, t0)
    if not P.dishes:  # không ai bình chọn: CBC báo Optimal nhưng objective là None
        return _result([], 0.0, "Optimal", True, t0)
    prob, y = _build_model(P)
    prob.solve(pulp.PULP_CBC_CMD(msg=False, timeLimit=time_limit))
    status, proven = _status_of(prob.sol_status, prob.status)
    if prob.sol_status not in (pulp.LpSolutionOptimal, pulp.LpSolutionIntegerFeasible):
        return _result([], 0.0, status, False, t0)  # chạm giờ mà chưa có nghiệm nào
    levels = _pick_levels(P, y)
    # value tính lại từ x.v để khớp cách A* cộng điểm; không cộng P.forced_value
    value = float(sum(x.v[t] for x, t in zip(P.dishes, levels, strict=True)))
    return _result(levels, value, status, proven, t0)
