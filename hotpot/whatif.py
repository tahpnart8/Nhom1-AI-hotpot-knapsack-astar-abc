"""Lý do món chưa gọi và đường cong ngân sách. Đặc tả: docs/04 mục 5, docs/05 mục 4."""

from __future__ import annotations

import math

from hotpot.data import Dish, Instance
from hotpot.model import EPS, Problem, build_problem, cost_of, gram_of
from hotpot.solver import solve

BANNED_REASON = "Bạn đã bỏ món này"


def _so_vn(v: float) -> str:
    """Số kiểu Việt Nam như fmt của bản JS: làm tròn nửa lên, nhóm nghìn bằng dấu chấm (42000 -> 42.000)."""
    return f"{math.floor(v + 0.5):,}".replace(",", ".")


def _dish_V(inst: Instance, d: Dish) -> int:
    """Điểm 1 phần V_d của món không có trong P (món bị bỏ).

    Bằng tổng phiếu × 10, hoặc V_override nếu có (docs/12 chốt 1, 2).
    """
    if inst.V_override is not None and d.id in inst.V_override:
        return inst.V_override[d.id]
    return 10 * sum(v.get(d.id, 0) for v in inst.votes)


def explain_unordered(inst: Instance, P: Problem, levels: list[int]) -> list[dict]:
    """Mỗi món được thích mà lượng 0, kể cả món bị bỏ.

    Trả list {id, name, V, reason, over_money, over_gram, banned} (docs/12 chốt 62).
    """
    if P.infeasible:
        return []  # bản JS ẩn bảng khi vô nghiệm
    if len(levels) != len(P.dishes):
        raise ValueError("levels phải dài bằng số món trong bài (len(P.dishes))")

    # mức tuyệt đối s = m + t của từng món trong bài; món đã ghim có m > 0 nên luôn là "đã gọi"
    in_problem = {x.dish.id: (x, x.m + t) for x, t in zip(P.dishes, levels, strict=True)}
    # phần còn trống của đơn hiện tại, tính lại từ dữ liệu món gốc như bản JS
    # (slack_m = ngân sách - tiền nồi - tiền mọi món trong đơn)
    used_m = sum(cost_of(x.dish, s) for x, s in in_problem.values())
    used_g = sum(gram_of(x.dish, s) for x, s in in_problem.values())
    slack_m = P.cap_money0 - used_m
    slack_g = P.cap_gram0 - used_g

    out = []
    for d in inst.dishes:  # thứ tự menu, như bản JS duyệt DISHES
        if d.id in inst.bans:
            V = _dish_V(inst, d)
            if V > 0:
                out.append({"id": d.id, "name": d.name, "V": V, "reason": BANNED_REASON,
                            "over_money": 0, "over_gram": 0.0, "banned": True})
            continue
        if d.id not in in_problem:
            continue  # món không ai thích (V = 0) không vào bài
        x, s = in_problem[d.id]
        if s > 0:
            continue
        # bước nhỏ nhất s = 1: nửa phần, hoặc 1 phần nếu món không có nửa phần
        c1, g1 = cost_of(d, 1), gram_of(d, 1)
        over_money = c1 - slack_m if c1 > slack_m else 0  # tiền int: so thẳng
        over_gram = g1 - slack_g if g1 > slack_g + EPS else 0.0  # gam float: dung sai 1e-9
        parts = []
        if over_money > 0:
            parts.append(f"vượt tiền {_so_vn(over_money)} đ")
        if over_gram > 0:
            parts.append(f"quá sức ăn {_so_vn(over_gram)} g")
        what = ", ".join(parts) or "làm giảm tổng điểm vì phải bớt món khác đáng giá hơn"
        out.append({"id": d.id, "name": d.name, "V": x.V,
                    "reason": f"Thêm {'nửa phần' if d.half else '1 phần'} sẽ {what}",
                    "over_money": over_money, "over_gram": over_gram, "banned": False})
    return out


def budget_curve(inst: Instance, mode: str = "auto", points: int = 15) -> list[dict]:
    """Tổng điểm theo khoảng 15 mức ngân sách: list {budget, value, status}, dùng solve(quick=True).

    Cách chọn mức như JS dòng 480–481 (docs/04 mục 5, docs/12 chốt 60): bước là bội 50.000 gần 10% ngân sách
    nhất, mức đầu khoảng 40% ngân sách (ít nhất tiền nồi + 1 bước), mức cuối không quá 1,8 lần ngân sách. Với
    points = 15 đây đúng là cách của JS; chốt 60 giữ cách này nên points chưa đổi số mức.
    value là tổng điểm hiển thị = value của solve + điểm ghim; mức vô nghiệm cho status "infeasible",
    value 0 (chốt 61). Không sửa inst.
    """
    if mode not in ("auto", "astar", "abc"):
        raise ValueError("mode phải là 'auto', 'astar' hoặc 'abc'")
    B, pot = inst.budget, inst.pot_price
    # math.floor(x + 0.5) là Math.round của JS; round() của Python làm tròn về số chẵn nên lệch mức
    step = max(50_000, math.floor(B * 0.1 / 50_000 + 0.5) * 50_000)
    b = max(pot + step, math.floor(B * 0.4 / step + 0.5) * step)
    out = []
    while b <= B * 1.8:
        P = build_problem(inst, budget=b)
        if P.infeasible:
            out.append({"budget": int(b), "value": 0.0, "status": "infeasible"})
        else:
            res = solve(P, mode=mode, quick=True)
            out.append({"budget": int(b), "value": res["value"] + P.forced_value, "status": res["status"]})
        b += step
    return out
