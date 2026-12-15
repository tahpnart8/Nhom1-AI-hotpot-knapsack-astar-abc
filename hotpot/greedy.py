"""Hàm repair dùng chung cho ABC và tham lam đối chứng. Đặc tả: docs/03 mục 2, docs/04 mục 3."""

from __future__ import annotations

import math
import time

from hotpot.model import EPS, Problem


def _ratio(dv: float, dc: float, dg: float, cap_m: float, cap_g: float) -> float:
    """Điểm trên tài nguyên đã chuẩn hoá theo hai trần tiền và gam (docs/03 mục 2)."""
    return dv / (dc / cap_m + dg / cap_g + 1e-12)


def _worst_last_step(P: Problem, s: list[int], cap_m: float, cap_g: float) -> int:
    """Món có bước cuối kém đáng giá nhất; -1 nếu không món nào bớt được."""
    worst, worst_ratio = -1, math.inf
    for i, x in enumerate(P.dishes):
        t = s[i]
        if t <= 0:
            continue
        r = _ratio(x.v[t] - x.v[t - 1], x.c[t] - x.c[t - 1], x.g[t] - x.g[t - 1], cap_m, cap_g)
        if r < worst_ratio:  # hoà thì giữ món đứng trước, như bản JS
            worst, worst_ratio = i, r
    return worst


def _best_next_step(P: Problem, s: list[int], used_m: int, used_g: float, cap_m: float, cap_g: float) -> int:
    """Món có bước kế tiếp đáng giá nhất mà thêm vào vẫn vừa; -1 nếu không còn bước nào vừa."""
    best, best_ratio = -1, -math.inf
    for i, x in enumerate(P.dishes):
        t = s[i]
        if t >= x.T:
            continue
        dc = x.c[t + 1] - x.c[t]
        dg = x.g[t + 1] - x.g[t]
        if used_m + dc > P.cap_money + EPS or used_g + dg > P.cap_gram + EPS:
            continue
        r = _ratio(x.v[t + 1] - x.v[t], dc, dg, cap_m, cap_g)
        if r > best_ratio:
            best, best_ratio = i, r
    return best


def repair(P: Problem, levels: list[int]) -> list[int]:
    """Bớt bước kém đáng giá nhất khi vượt, rồi thêm bước đáng giá nhất còn vừa.

    Trả list mới, không sửa list đầu vào. Port hàm repair trong abc() của reference/demo_chot_mon_lau.html.
    """
    s = list(levels)
    cap_m = max(P.cap_money, 1)
    cap_g = max(P.cap_gram, 1)
    used_m = sum(x.c[t] for x, t in zip(P.dishes, s, strict=True))
    used_g = sum(x.g[t] for x, t in zip(P.dishes, s, strict=True))

    # 1) còn vượt tiền hoặc gam thì bớt một mức ở món có bước cuối kém đáng giá nhất
    while used_m > P.cap_money + EPS or used_g > P.cap_gram + EPS:
        i = _worst_last_step(P, s, cap_m, cap_g)
        if i < 0:
            break
        x, t = P.dishes[i], s[i]
        used_m -= x.c[t] - x.c[t - 1]
        used_g -= x.g[t] - x.g[t - 1]
        s[i] = t - 1

    # 2) thêm dần bước đáng giá nhất còn vừa, tới khi không thêm được nữa (nghiệm "đầy")
    while True:
        i = _best_next_step(P, s, used_m, used_g, cap_m, cap_g)
        if i < 0:
            break
        x, t = P.dishes[i], s[i]
        used_m += x.c[t + 1] - x.c[t]
        used_g += x.g[t + 1] - x.g[t]
        s[i] = t + 1
    return s


def greedy(P: Problem) -> dict:
    """Tham lam đối chứng = repair([0] * D). Trả dict: levels, value, status, time_s."""
    t0 = time.perf_counter()
    if P.infeasible:
        return {"levels": [], "value": 0.0, "status": "infeasible", "time_s": time.perf_counter() - t0}
    levels = repair(P, [0] * len(P.dishes))
    value = float(sum(x.v[t] for x, t in zip(P.dishes, levels, strict=True)))
    return {"levels": levels, "value": value, "status": "feasible", "time_s": time.perf_counter() - t0}
