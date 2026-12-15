"""Test A* (P3-B1). Bài dựng tay chạy ngay; test dùng bàn mẫu chờ build_problem (#12) vào main."""

import pytest

from hotpot.astar import _frac_linear, root_upper_bound
from hotpot.data import Dish
from hotpot.model import DishLevels, Problem

R = 0.6


# ---------- dựng bài bằng tay theo docs/01 mục 3 (không gọi model vì #12 chưa có) ----------

def _cost(d: Dish, s: int) -> int:
    return (s // 2) * d.price + (s % 2) * d.hp if d.half else s * d.price


def _gram(d: Dish, s: int) -> float:
    return (s / 2 if d.half else s) * d.g


def _value(d: Dish, s: int, V: int, r: float = R) -> float:
    q = s / 2 if d.half else float(s)
    u, k = 0.0, 0
    while q - k >= 1:
        u += r**k
        k += 1
    return V * (u + (q - k) * r**k)


def _levels(d: Dish, V: int, T: int) -> DishLevels:
    return DishLevels(
        dish=d,
        V=V,
        m=0,
        T=T,
        c=[_cost(d, t) for t in range(T + 1)],
        g=[_gram(d, t) for t in range(T + 1)],
        v=[_value(d, t, V) for t in range(T + 1)],
        step_c=min(d.hp, d.price - d.hp) if d.half else d.price,
        step_g=d.g / 2 if d.half else d.g,
    )


def _problem(dishes: list[DishLevels], cap_money: int, cap_gram: float) -> Problem:
    return Problem(
        dishes=dishes,
        cap_money=cap_money,
        cap_gram=cap_gram,
        cap_money0=cap_money,
        cap_gram0=cap_gram,
        forced_value=0.0,
        budget=cap_money,
        infeasible=cap_money < 0 or cap_gram < 0,
        r=R,
    )


DISH_A = Dish("a", "Món A", "Bò", 100000, 200.0, True, 55000)  # step_c 45.000, step_g 100
DISH_B = Dish("b", "Món B", "Rau", 40000, 250.0, False, 0)  # step_c 40.000, step_g 250


def _small_problem() -> Problem:
    # A: v = 0, 10, 20, 26, 32 (dv 10, 10, 6, 6); B: v = 0, 10, 16 (dv 10, 6)
    return _problem([_levels(DISH_A, 20, 4), _levels(DISH_B, 10, 2)], 200000, 500.0)


# ---------- cận ----------

def test_frac_linear_bo_qua_tang_nho_hon_k():
    ks, vs, ws = [0, 1, 1], [10.0, 6.0, 4.0], [100.0, 100.0, 100.0]
    assert _frac_linear(ks, vs, ws, 0, 250.0) == pytest.approx(18.0)
    assert _frac_linear(ks, vs, ws, 1, 150.0) == pytest.approx(8.0)
    assert _frac_linear(ks, vs, ws, 2, 1000.0) == 0.0


def test_root_upper_bound_ba_kieu_can_tinh_tay():
    P = _small_problem()
    # gam: A1..A4 (400 g, 32 điểm) rồi 100/250 của B1 -> 36
    assert root_upper_bound(P, "gram") == pytest.approx(36.0, abs=1e-6)
    # tiền: B1, A1, A2, B2 (165.000, 36 điểm) rồi 30.000/45.000 của A3 -> 40
    assert root_upper_bound(P, "money") == pytest.approx(40.0, abs=1e-6)
    assert root_upper_bound(P) == pytest.approx(36.0, abs=1e-6)


def test_root_upper_bound_khong_sua_problem():
    P = _small_problem()
    before = [list(x.v) for x in P.dishes]
    root_upper_bound(P)
    assert [x.dish.id for x in P.dishes] == ["a", "b"]
    assert [list(x.v) for x in P.dishes] == before


def test_root_upper_bound_khong_hop_le():
    with pytest.raises(ValueError):
        root_upper_bound(_small_problem(), "abc")
