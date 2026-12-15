"""Test thuật toán đàn ong ABC số nguyên (docs/03 mục 5, spec issue #20)."""

import copy
import random
from pathlib import Path

import pytest

from hotpot.abc_colony import abc
from hotpot.data import Dish, Instance, load_menu, load_preset
from hotpot.model import EPS, DishLevels, Problem, build_problem, check_feasible

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["levels", "value", "status", "time_s", "evals", "scouts", "history"]
OPT = {"ban_4_nguoi": 295, "ban_10_nguoi": 1089}


# ---- Bài dựng tay: chạy được ngay, không cần data.py và model.py ----

def _dish_levels(i: int, c: list[int], g: list[float], v: list[float]) -> DishLevels:
    dish = Dish(id=f"m{i}", name=f"Món {i}", cat="Thử", price=max(c[-1], 1), g=1.0, half=False, hp=0)
    return DishLevels(dish=dish, V=10, m=0, T=len(c) - 1, c=c, g=g, v=v, step_c=1, step_g=1.0)


def _problem(dishes: list[DishLevels], cap_money: int, cap_gram: float) -> Problem:
    return Problem(dishes=dishes, cap_money=cap_money, cap_gram=cap_gram, cap_money0=cap_money,
                   cap_gram0=cap_gram, forced_value=0.0, budget=cap_money,
                   infeasible=cap_money < -EPS or cap_gram < -EPS, r=0.6)


def _random_problem(seed: int) -> Problem:
    """Bài ngẫu nhiên 3-12 món, lợi ích giảm dần, trần bằng 20-60% tổng nên bị chặn thật."""
    rng = random.Random(seed)
    dishes = []
    for i in range(rng.randint(3, 12)):
        T = rng.randint(1, 8)
        c, g, v = [0], [0.0], [0.0]
        gain = rng.uniform(5.0, 40.0)
        for _ in range(T):
            c.append(c[-1] + rng.choice([25000, 44000, 79000, 120000]))
            g.append(g[-1] + rng.choice([50.0, 75.0, 90.0, 150.0]))
            v.append(v[-1] + gain)
            gain *= 0.6
        dishes.append(_dish_levels(i, c, g, v))
    cap_money = int(sum(x.c[-1] for x in dishes) * rng.uniform(0.2, 0.6))
    cap_gram = sum(x.g[-1] for x in dishes) * rng.uniform(0.2, 0.6)
    return _problem(dishes, cap_money, cap_gram)


def _fits_and_full(P: Problem, levels: list[int]) -> bool:
    pairs = list(zip(P.dishes, levels, strict=True))
    if not all(0 <= t <= x.T for x, t in pairs):
        return False
    um, ug = sum(x.c[t] for x, t in pairs), sum(x.g[t] for x, t in pairs)
    if um > P.cap_money + EPS or ug > P.cap_gram + EPS:
        return False
    # "đầy": không món nào thêm được một bước mà vẫn vừa
    return not any(
        t < x.T
        and um + x.c[t + 1] - x.c[t] <= P.cap_money + EPS
        and ug + x.g[t + 1] - x.g[t] <= P.cap_gram + EPS
        for x, t in pairs
    )


def _value(P: Problem, levels: list[int]) -> float:
    return sum(x.v[t] for x, t in zip(P.dishes, levels, strict=True))


def _check_result(P: Problem, res: dict, SN: int = 20, MCN: int = 150) -> None:
    """Các bất biến mọi lần chạy hợp lệ phải giữ."""
    assert list(res) == KEYS
    assert res["status"] == "feasible"
    assert len(res["levels"]) == len(P.dishes)
    assert _fits_and_full(P, res["levels"])
    assert res["value"] == pytest.approx(_value(P, res["levels"]), abs=1e-9)
    h = res["history"]
    assert len(h) == MCN + 1
    assert all(h[c] >= h[c - 1] for c in range(1, len(h)))
    assert h[-1] == res["value"]
    assert res["scouts"] >= 0
    assert res["evals"] == SN + 2 * SN * MCN + res["scouts"]
    assert res["time_s"] >= 0


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_abc_bai_tu_dung_giu_bat_bien(seed):
    P = _random_problem(seed)
    _check_result(P, abc(P, seed=seed))


@pytest.mark.parametrize(("SN", "limit", "MCN"), [(2, 1, 5), (5, 3, 20), (20, 40, 0)])
def test_abc_bai_tu_dung_tham_so_khac(SN, limit, MCN):
    P = _random_problem(7)
    _check_result(P, abc(P, SN=SN, limit=limit, MCN=MCN, seed=4), SN=SN, MCN=MCN)


def test_abc_bai_tu_dung_tai_lap_va_khong_dung_rng_toan_cuc():
    P = _random_problem(11)
    random.seed(123)
    state = random.getstate()
    r1, r2 = abc(P, seed=3), abc(P, seed=3)
    assert random.getstate() == state
    for k in ("levels", "value", "history", "evals", "scouts"):
        assert r1[k] == r2[k]


def test_abc_bai_tu_dung_trinh_sat():
    P = _random_problem(5)
    assert abc(P, SN=4, limit=10**9, MCN=30, seed=2)["scouts"] == 0
    assert abc(P, SN=4, limit=0, MCN=30, seed=2)["scouts"] > 0  # limit 0: nguồn nào đứng yên là bị thay


def test_abc_bai_tu_dung_khong_sua_P():
    P = _random_problem(9)
    before = copy.deepcopy(P)
    abc(P, MCN=20, seed=1)
    assert P == before


def test_abc_bai_vo_nghiem_tu_dung():
    P = _problem([_dish_levels(0, c=[0, 50], g=[0, 10.0], v=[0, 5.0])], cap_money=-1000, cap_gram=300.0)
    res = abc(P)
    assert list(res) == KEYS
    assert res["status"] == "infeasible"
    assert res["levels"] == [] and res["value"] == 0
    assert res["evals"] == 0 and res["scouts"] == 0 and res["history"] == []


def test_abc_khong_co_mon():
    res = abc(_problem([], cap_money=500000, cap_gram=900.0), MCN=7)
    assert list(res) == KEYS
    assert res["status"] == "feasible"
    assert res["levels"] == [] and res["value"] == 0.0
    assert res["evals"] == 0 and res["scouts"] == 0
    assert res["history"] == [0.0] * 8  # docs/12 chốt 57


@pytest.mark.parametrize("SN", [1, 0, -3])
def test_abc_SN_khong_hop_le(SN):
    with pytest.raises(ValueError):
        abc(_random_problem(1), SN=SN)


# ---- Test bắt buộc trên bàn mẫu (spec issue #20) ----
# Bỏ qua cho tới khi hotpot/data.py và hotpot/model.py (P1-A1, P1-A2) có trên main.

def _demo(name: str, budget: int | None = None) -> tuple[Instance, Problem]:
    try:
        dishes = load_menu(str(ROOT / "data" / "menu_demo.csv"))
        inst = load_preset(str(ROOT / "data" / "presets_demo.json"), name, dishes)
        P = build_problem(inst, budget)
    except NotImplementedError:
        pytest.skip("chờ hotpot/data.py và hotpot/model.py (P1-A1, P1-A2)")
    return inst, P


@pytest.mark.parametrize(("name", "n_dishes"), [("ban_4_nguoi", 30), ("ban_10_nguoi", 34)])
def test_abc_hop_le_ban_mau(name, n_dishes):
    inst, P = _demo(name)
    res = abc(P, seed=1)
    assert res["status"] == "feasible"
    assert len(res["levels"]) == n_dishes
    assert all(0 <= t <= x.T for x, t in zip(P.dishes, res["levels"], strict=True))
    assert check_feasible(inst, P, res["levels"])
    assert res["value"] == pytest.approx(_value(P, res["levels"]), abs=1e-9)
    assert res["value"] <= OPT[name] + 1e-6


def test_abc_tai_lap_theo_seed():
    _, P = _demo("ban_4_nguoi")
    r1, r2 = abc(P, seed=3), abc(P, seed=3)
    for k in ("levels", "value", "history", "evals", "scouts"):
        assert r1[k] == r2[k]


def _count_near_opt(name: str, seeds: range) -> int:
    inst, P = _demo(name)
    count = 0
    for seed in seeds:
        res = abc(P, seed=seed)
        assert check_feasible(inst, P, res["levels"])
        count += res["value"] >= 0.95 * OPT[name]
    return count


@pytest.mark.parametrize("name", ["ban_4_nguoi", "ban_10_nguoi"])
def test_abc_gan_toi_uu_5_seed(name):
    # bản nhanh chạy mặc định (docs/12 chốt 59); bản 30 seed đánh dấu slow
    assert _count_near_opt(name, range(1, 6)) == 5


@pytest.mark.slow
@pytest.mark.parametrize("name", ["ban_4_nguoi", "ban_10_nguoi"])
def test_abc_gan_toi_uu_30_seed(name):
    assert _count_near_opt(name, range(1, 31)) >= 28


@pytest.mark.parametrize("MCN", [150, 10, 0])
def test_abc_history(MCN):
    _, P = _demo("ban_4_nguoi")
    res = abc(P, MCN=MCN, seed=1)
    h = res["history"]
    assert len(h) == MCN + 1
    assert all(h[c] >= h[c - 1] for c in range(1, len(h)))
    assert h[-1] == res["value"]


@pytest.mark.parametrize("name", ["ban_4_nguoi", "ban_10_nguoi"])
def test_abc_dem_evals_scouts(name):
    _, P = _demo(name)
    res = abc(P, seed=1)
    assert res["scouts"] >= 0
    assert res["evals"] == 20 + 2 * 20 * 150 + res["scouts"]


def test_abc_khong_trinh_sat_khi_limit_lon():
    _, P = _demo("ban_4_nguoi")
    res = abc(P, limit=10**9)
    assert res["scouts"] == 0
    assert res["evals"] == 20 + 2 * 20 * 150


def test_abc_vo_nghiem():
    _, P = _demo("ban_4_nguoi", 100_000)  # nhỏ hơn tiền nồi 188.000
    res = abc(P)
    assert res["status"] == "infeasible"
    assert res["levels"] == []
    assert res["evals"] == 0


def test_abc_khong_sua_P():
    _, P = _demo("ban_4_nguoi")
    before = copy.deepcopy(P.dishes)
    abc(P, seed=1)
    assert P.dishes == before

