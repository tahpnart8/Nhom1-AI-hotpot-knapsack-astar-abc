"""Test A* (P3-B1). Bài dựng tay chạy ngay; test dùng bàn mẫu chờ build_problem (#12) vào main."""

import itertools
import math
import random

import pytest

from hotpot.astar import _frac_linear, astar, root_upper_bound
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


# ---------- vòng lặp A* ----------

def _random_problem(seed: int, n: int = 4) -> Problem:
    """Bài nhỏ ngẫu nhiên: 2 người (300 + 450 g), V = 10 hoặc 20 mỗi người, trần S như docs/01 mục 4."""
    rng = random.Random(seed)
    cap_gram = 750.0
    cap_money = rng.randint(150, 400) * 1000
    dishes = []
    for j in range(n):
        price = rng.randint(3, 20) * 10000
        half = rng.random() < 0.5
        hp = math.floor(0.55 * price / 1000 + 0.5) * 1000 if half else 0
        d = Dish(f"d{j}", f"Món {j}", "Bò", price, float(rng.choice([100, 150, 200, 250])), half, hp)
        V = 10 * (rng.randint(1, 2) + rng.randint(1, 2))
        S = 0
        while _gram(d, S + 1) <= cap_gram + 1e-9 and _cost(d, S + 1) <= cap_money:
            S += 1
        dishes.append(_levels(d, V, S))
    return _problem(dishes, cap_money, cap_gram)


def _brute_force(P: Problem) -> float:
    best = 0.0
    for lv in itertools.product(*(range(x.T + 1) for x in P.dishes)):
        cost = sum(x.c[t] for x, t in zip(P.dishes, lv, strict=True))
        gram = sum(x.g[t] for x, t in zip(P.dishes, lv, strict=True))
        if cost <= P.cap_money + 1e-9 and gram <= P.cap_gram + 1e-9:
            best = max(best, sum(x.v[t] for x, t in zip(P.dishes, lv, strict=True)))
    return best


def _feasible(P: Problem, levels: list[int]) -> bool:
    """Kiểm độc lập từ món gốc, thay check_feasible cho tới khi #12 vào main."""
    if len(levels) != len(P.dishes):
        return False
    cost = sum(_cost(x.dish, t) for x, t in zip(P.dishes, levels, strict=True))
    gram = sum(_gram(x.dish, t) for x, t in zip(P.dishes, levels, strict=True))
    return all(0 <= t <= x.T for x, t in zip(P.dishes, levels, strict=True)) and (
        cost <= P.cap_money and gram <= P.cap_gram + 1e-9
    )


def _score(P: Problem, levels: list[int]) -> float:
    return sum(x.v[t] for x, t in zip(P.dishes, levels, strict=True))


def test_astar_bai_nho_tinh_tay():
    P = _small_problem()
    res = astar(P)
    assert set(res) == {
        "levels", "value", "status", "time_s", "nodes_expanded",
        "nodes_generated", "open_max", "upper_bound", "root_ub",
    }
    assert res["status"] == "optimal"
    assert res["value"] == pytest.approx(_brute_force(P), abs=1e-6)
    assert res["upper_bound"] == pytest.approx(res["value"], abs=1e-6)
    assert res["root_ub"] == pytest.approx(root_upper_bound(P), abs=1e-6)
    assert res["root_ub"] >= res["value"] - 1e-6
    assert _feasible(P, res["levels"])
    assert _score(P, res["levels"]) == pytest.approx(res["value"], abs=1e-6)


@pytest.mark.parametrize("seed", range(30))
def test_astar_trung_vet_can(seed):
    P = _random_problem(seed)
    opt = _brute_force(P)
    for bound in ("min", "gram", "money"):
        res = astar(P, bound=bound)
        assert res["status"] == "optimal"
        assert res["value"] == pytest.approx(opt, abs=1e-6)
        assert res["root_ub"] == pytest.approx(root_upper_bound(P, bound), abs=1e-6)
        assert res["root_ub"] >= opt - 1e-6
        assert _feasible(P, res["levels"])
        assert _score(P, res["levels"]) == pytest.approx(opt, abs=1e-6)


def test_astar_khong_co_mon():
    res = astar(_problem([], 100000, 300.0))
    assert res["status"] == "optimal"
    assert res["value"] == 0.0
    assert res["levels"] == []
    assert res["nodes_generated"] == 1
    assert res["nodes_expanded"] == 0


# ---------- incumbent ----------

@pytest.mark.parametrize("seed", range(10))
def test_astar_incumbent_bang_opt(seed):
    P = _random_problem(seed)
    opt = _brute_force(P)
    plain = astar(P)
    res = astar(P, incumbent=opt)
    # chốt 12: value = L, upper_bound = L, levels = []
    assert res["status"] == "incumbent_optimal"
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert res["upper_bound"] == pytest.approx(opt, abs=1e-6)
    assert res["levels"] == []
    assert res["open_max"] <= plain["open_max"]
    assert res["root_ub"] == pytest.approx(plain["root_ub"], abs=1e-6)


@pytest.mark.parametrize("seed", range(10))
def test_astar_incumbent_thap_hon_opt(seed):
    P = _random_problem(seed)
    opt = _brute_force(P)
    res = astar(P, incumbent=opt - 5)
    assert res["status"] == "optimal"
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert _feasible(P, res["levels"])


def test_astar_incumbent_cao_hon_can_goc():
    P = _small_problem()
    res = astar(P, incumbent=1000)
    assert res["status"] == "incumbent_optimal"
    assert res["nodes_generated"] == 1  # gốc vẫn được tạo nhưng không vào OPEN
    assert res["nodes_expanded"] == 0
    assert res["open_max"] == 0


# ---------- giới hạn nút sinh ra và thời gian ----------

def test_astar_node_limit_1():
    P = _small_problem()
    res = astar(P, node_limit=1)
    assert res["status"] == "limit"
    assert res["nodes_generated"] == 1
    assert res["nodes_expanded"] == 0
    assert res["value"] == 0.0
    assert res["levels"] == [0] * len(P.dishes)
    assert res["upper_bound"] == pytest.approx(res["root_ub"], abs=1e-6)


@pytest.mark.parametrize("seed", range(5))
def test_astar_node_limit_nho(seed):
    P = _random_problem(seed, n=8)
    opt = astar(P)["value"]
    full = astar(P)["nodes_generated"]
    assert full > 10
    limit = full // 2
    res = astar(P, node_limit=limit)
    assert res["status"] == "limit"
    assert res["value"] == 0.0
    assert limit <= res["nodes_generated"] <= limit + max(x.T for x in P.dishes) + 1
    assert opt - 1e-6 <= res["upper_bound"] <= res["root_ub"] + 1e-6


def test_astar_time_limit_0():
    res = astar(_random_problem(0, n=8), time_limit=0)
    assert res["status"] == "limit"
    assert res["nodes_expanded"] == 0
    assert res["upper_bound"] == pytest.approx(res["root_ub"], abs=1e-6)


# ---------- bài vô nghiệm ----------

def test_astar_vo_nghiem():
    P = _problem([_levels(DISH_A, 20, 0), _levels(DISH_B, 10, 0)], -88000, 500.0)
    assert P.infeasible
    res = astar(P)
    assert res["status"] == "infeasible"
    assert res["value"] == 0.0
    assert res["levels"] == []
    assert res["upper_bound"] == 0.0
    assert res["root_ub"] == 0.0
    assert res["nodes_generated"] == res["nodes_expanded"] == res["open_max"] == 0
    assert root_upper_bound(P) == 0.0
    for bound in ("gram", "money"):
        assert astar(P, bound=bound)["status"] == "infeasible"
        assert root_upper_bound(P, bound) == 0.0


def test_astar_bound_khong_hop_le():
    with pytest.raises(ValueError):
        astar(_small_problem(), bound="abc")


def test_astar_ngan_sach_vua_het():
    # cap_money = 0: chỉ đơn rỗng hợp lệ
    P = _problem([_levels(DISH_A, 20, 0), _levels(DISH_B, 10, 0)], 0, 500.0)
    res = astar(P)
    assert res["status"] == "optimal"
    assert res["value"] == 0.0
    assert res["root_ub"] == 0.0
    assert res["levels"] == [0, 0]
