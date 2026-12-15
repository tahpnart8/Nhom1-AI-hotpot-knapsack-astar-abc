"""Test repair và tham lam đối chứng (docs/03 mục 2, docs/04 mục 3)."""

import json
import random
from pathlib import Path

import pytest

from hotpot.data import Dish, load_menu, load_preset
from hotpot.greedy import greedy, repair
from hotpot.model import EPS, DishLevels, Problem, build_problem, check_feasible

ROOT = Path(__file__).resolve().parents[1]


def _dish_levels(i: int, c: list[int], g: list[float], v: list[float]) -> DishLevels:
    """Món dựng tay với các mảng c, g, v cho sẵn (mức tương đối t = 0..T)."""
    dish = Dish(id=f"m{i}", name=f"Món {i}", cat="Thử", price=max(c[-1], 1), g=1.0, half=False, hp=0)
    return DishLevels(dish=dish, V=10, m=0, T=len(c) - 1, c=c, g=g, v=v, step_c=1, step_g=1.0)


def _problem(dishes: list[DishLevels], cap_money: int, cap_gram: float) -> Problem:
    return Problem(
        dishes=dishes,
        cap_money=cap_money,
        cap_gram=cap_gram,
        cap_money0=cap_money,
        cap_gram0=cap_gram,
        forced_value=0.0,
        budget=cap_money,
        infeasible=cap_money < -EPS or cap_gram < -EPS,
    )


def _two_dishes() -> Problem:
    # Ngân sách 100 chỉ đủ một bước của mỗi món; gam không chặn.
    a = _dish_levels(0, c=[0, 50, 100], g=[0, 10, 20], v=[0, 10, 16])
    b = _dish_levels(1, c=[0, 40, 80], g=[0, 10, 20], v=[0, 12, 18])
    return _problem([a, b], cap_money=100, cap_gram=1000)


def _random_problem(rng: random.Random) -> Problem:
    dishes = []
    for i in range(rng.randint(1, 7)):
        T = rng.randint(0, 6)
        c, g, v = [0], [0.0], [0.0]
        for _ in range(T):
            c.append(c[-1] + rng.choice([1000, 25000, 44000, 79000, 120000]))
            g.append(g[-1] + rng.choice([50.0, 75.0, 90.0, 150.0]))
            v.append(v[-1] + rng.uniform(0.0, 20.0))
        dishes.append(_dish_levels(i, c, g, v))
    total_m = sum(x.c[-1] for x in dishes)
    total_g = sum(x.g[-1] for x in dishes)
    # trần bằng 10-90% tổng, nên đặt mọi món ở mức cao nhất thường vượt cả tiền lẫn gam
    cap_money = int(total_m * rng.uniform(0.1, 0.9))
    cap_gram = total_g * rng.uniform(0.1, 0.9)
    return _problem(dishes, cap_money=cap_money, cap_gram=cap_gram)


def _used(P: Problem, levels: list[int]) -> tuple[int, float]:
    pairs = list(zip(P.dishes, levels, strict=True))
    return sum(x.c[t] for x, t in pairs), sum(x.g[t] for x, t in pairs)


def _fits(P: Problem, levels: list[int]) -> bool:
    used_m, used_g = _used(P, levels)
    in_range = all(0 <= t <= x.T for x, t in zip(P.dishes, levels, strict=True))
    return in_range and used_m <= P.cap_money + EPS and used_g <= P.cap_gram + EPS


def _is_full(P: Problem, levels: list[int]) -> bool:
    """Không món nào thêm được một bước mà vẫn vừa."""
    used_m, used_g = _used(P, levels)
    for x, t in zip(P.dishes, levels, strict=True):
        if t < x.T and used_m + x.c[t + 1] - x.c[t] <= P.cap_money + EPS:
            if used_g + x.g[t + 1] - x.g[t] <= P.cap_gram + EPS:
                return False
    return True


def test_repair_drops_worst_steps_then_fits():
    P = _two_dishes()
    # [2, 2] tốn 180 > 100: bớt bước cuối của món 0 (tỉ lệ thấp nhất) rồi của món 1.
    assert repair(P, [2, 2]) == [1, 1]


def test_repair_does_not_change_input():
    P = _two_dishes()
    levels = [2, 2]
    repair(P, levels)
    assert levels == [2, 2]


def test_repair_random_inputs_fit_and_are_full():
    rng = random.Random(14)
    for _ in range(300):
        P = _random_problem(rng)
        over = [x.T for x in P.dishes]
        random_start = [rng.randint(0, x.T) for x in P.dishes]
        for start in (over, random_start, [0] * len(P.dishes)):
            levels = repair(P, start)
            assert _fits(P, levels)
            assert _is_full(P, levels)


def test_greedy_is_repair_of_zeros():
    P = _two_dishes()
    res = greedy(P)
    assert {"levels", "value", "status", "time_s"} <= set(res)
    assert res["levels"] == repair(P, [0, 0]) == [1, 1]
    assert res["value"] == pytest.approx(22.0, abs=1e-6)
    assert res["status"] == "feasible"
    assert res["time_s"] >= 0


def test_greedy_is_deterministic():
    P = _random_problem(random.Random(3))
    assert greedy(P)["levels"] == greedy(P)["levels"]


def test_greedy_empty_problem():
    res = greedy(_problem([], cap_money=500000, cap_gram=900.0))
    assert res["levels"] == []
    assert res["value"] == 0.0
    assert res["status"] == "feasible"


def test_greedy_infeasible_problem_does_not_crash():
    P = _problem([_dish_levels(0, c=[0, 50], g=[0, 10], v=[0, 5])], cap_money=-1000, cap_gram=300.0)
    res = greedy(P)
    assert res["status"] == "infeasible"
    assert res["levels"] == []


def _demo(name: str):
    """Bàn mẫu thật; bỏ qua khi data.py và model.py (P1-A1, P1-A2) chưa có trên main."""
    try:
        dishes = load_menu(str(ROOT / "data" / "menu_demo.csv"))
        inst = load_preset(str(ROOT / "data" / "presets_demo.json"), name, dishes)
        P = build_problem(inst)
    except NotImplementedError:
        pytest.skip("chờ hotpot/data.py và hotpot/model.py (P1-A1, P1-A2)")
    expected = json.loads((ROOT / "tests" / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))
    return inst, P, expected[name]


@pytest.mark.parametrize("name", ["ban_4_nguoi", "ban_10_nguoi"])
def test_greedy_on_demo_tables(name):
    inst, P, expected = _demo(name)
    res = greedy(P)
    assert res["status"] == "feasible"
    assert check_feasible(inst, P, res["levels"])
    assert _is_full(P, res["levels"])
    assert 0 < res["value"] <= expected["optimal_value"] + 1e-6


@pytest.mark.parametrize("name", ["ban_4_nguoi", "ban_10_nguoi"])
def test_repair_overfull_demo_order_passes_check_feasible(name):
    inst, P, _ = _demo(name)
    levels = repair(P, [x.T for x in P.dishes])
    assert check_feasible(inst, P, levels)
    assert _is_full(P, levels)
