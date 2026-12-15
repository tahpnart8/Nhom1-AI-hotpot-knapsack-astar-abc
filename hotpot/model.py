"""Mô hình toán, nguồn sự thật: docs/01-mo-hinh-toan.md. Port từ reference/demo_chot_mon_lau.html."""

from __future__ import annotations

from dataclasses import dataclass

from hotpot.data import Dish, Instance

APPETITE_G = {"it": 300, "vua": 450, "nhieu": 600}
DEFAULT_R = 0.6
EPS = 1e-9


@dataclass
class DishLevels:
    """Một món đã vào bài toán, với các mảng theo mức tương đối t."""

    dish: Dish
    V: int
    m: int
    T: int
    c: list[int]
    g: list[float]
    v: list[float]
    step_c: int
    step_g: float


@dataclass
class Problem:
    dishes: list[DishLevels]
    cap_money: int  # sau khi trừ nồi và ghim
    cap_gram: float
    cap_money0: int  # trước khi trừ ghim
    cap_gram0: float
    forced_value: float
    budget: int
    infeasible: bool
    r: float  # hệ số giảm, để to_order tính điểm tuyệt đối khi có ghim (docs/12 chốt 7)


def qty(d: Dish, s: int) -> float:
    """Lượng phần ứng với mức s (docs/01 mục 3): s là số nửa phần nếu món có nửa phần."""
    return s / 2 if d.half else float(s)  # phải dùng "/" chứ không "//", nếu không 0,5 phần thành 0


def cost_of(d: Dish, s: int) -> int:
    """Tiền thật của mức s, luôn là int: mỗi cặp nửa phần tính một phần nguyên, nửa lẻ tính giá nửa phần."""
    if d.half:
        return (s // 2) * d.price + (s % 2) * d.hp
    return s * d.price


def gram_of(d: Dish, s: int) -> float:
    return qty(d, s) * d.g


def utility(q: float, r: float) -> float:
    """u(q, r) giảm dần: đĩa nguyên thứ k được r^(k-1), nửa đĩa được nửa giá trị đĩa dở (docs/01 mục 3)."""
    u, k = 0.0, 0
    while q - k >= 1:
        u += r**k
        k += 1
    return u + (q - k) * r**k


def value_of(d: Dish, s: int, V: int, r: float) -> float:
    """Điểm của mức s; V là V_d đã nhân 10 (tổng phiếu × 10, docs/12 chốt 1)."""
    return V * utility(qty(d, s), r)


def build_problem(inst: Instance, budget: int | None = None) -> Problem:
    """Tiền xử lý docs/01 mục 5: trừ nồi, bỏ món V = 0 và món bị ban, trừ ghim, dựng c/g/v."""
    raise NotImplementedError


def check_feasible(inst: Instance, P: Problem, levels: list[int]) -> bool:
    """Kiểm tra độc lập từ dữ liệu món gốc (docs/04 mục 4), không dùng mảng c, g đã tính sẵn.

    Mỗi phần tử của levels phải là int thuần của Python (numpy int thì đổi bằng int(t) trước khi gọi).
    """
    if P.infeasible or len(levels) != len(P.dishes):
        return False
    by_id = {d.id: d for d in inst.dishes}
    cost, gram = inst.pot_price, 0.0
    for x, t in zip(P.dishes, levels, strict=True):
        if not isinstance(t, int) or t < 0 or t > x.T:
            return False
        did = x.dish.id
        if did in inst.bans or did not in by_id or x.m != inst.pins.get(did, 0):
            return False
        s = x.m + t  # mức tuyệt đối, đã gồm phần ghim
        cost += cost_of(by_id[did], s)
        gram += gram_of(by_id[did], s)
    # So với P.budget chứ không phải inst.budget vì build_problem(inst, budget=...) có thể dùng mức khác
    return cost <= P.budget and gram <= sum(inst.appetites_g) + EPS


def to_order(P: Problem, levels: list[int]) -> list[dict]:
    """Đổi levels sang list {id, name, s, qty, cost, grams, value} (docs/05 mục 3)."""
    raise NotImplementedError
