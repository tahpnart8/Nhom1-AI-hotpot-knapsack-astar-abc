"""Test hotpot/model.py (P1-A2): tiền, gam, điểm, dựng bài toán, kiểm tra nghiệm."""

import json
from pathlib import Path

import pytest

from hotpot.data import Dish, Instance, load_menu, load_preset
from hotpot.model import (
    DishLevels,
    Problem,
    build_problem,
    check_feasible,
    cost_of,
    gram_of,
    qty,
    utility,
    value_of,
)

ROOT = Path(__file__).parent.parent
FIXTURE = json.loads((ROOT / "tests" / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def menu() -> list[Dish]:
    return load_menu(str(ROOT / "data" / "menu_demo.csv"))


def table(menu: list[Dish], name: str):
    """Bàn mẫu mới mỗi lần gọi, để test sửa pins hay bans không ảnh hưởng test khác."""
    return load_preset(str(ROOT / "data" / "presets_demo.json"), name, menu)


# Dish dựng tay, đúng dòng đầu của menu_demo.csv và món không có nửa phần
BO1 = Dish("bo1", "Ba chỉ bò Mỹ", "Bò", 169000, 200.0, True, 93000)
RN6 = Dish("rn6", "Bắp Mỹ", "Rau & nấm", 39000, 250.0, False, 0)


def test_bo1_table_money_gram():
    # docs/01 mục 3, s = 0..6
    assert [qty(BO1, s) for s in range(7)] == [0, 0.5, 1, 1.5, 2, 2.5, 3]
    assert [cost_of(BO1, s) for s in range(7)] == [0, 93000, 169000, 262000, 338000, 431000, 507000]
    assert [gram_of(BO1, s) for s in range(7)] == [0, 100, 200, 300, 400, 500, 600]


def test_no_half_dish():
    assert [qty(RN6, s) for s in (1, 2, 3)] == [1, 2, 3]
    assert [cost_of(RN6, s) for s in (1, 2, 3)] == [39000, 78000, 117000]
    assert [gram_of(RN6, s) for s in (1, 2, 3)] == [250, 500, 750]
    assert type(cost_of(RN6, 2)) is int
    assert type(cost_of(BO1, 3)) is int
    assert qty(BO1, 1) == pytest.approx(0.5, abs=1e-9)  # không bị chia nguyên thành 0


def test_utility():
    # docs/01 mục 3, r = 0,6
    expected = {0: 0, 0.5: 0.5, 1: 1, 1.5: 1.3, 2: 1.6, 2.5: 1.78, 3: 1.96, 3.5: 2.068}
    for q, u in expected.items():
        assert utility(q, 0.6) == pytest.approx(u, abs=1e-9), q
    assert utility(2.5, 1.0) == pytest.approx(2.5, abs=1e-9)  # r = 1 thì u(q) = q


def test_bo1_table_value():
    # V = 10 người × 10 = 100; điểm s = 0..6 ở docs/01 mục 3
    values = [value_of(BO1, s, 100, 0.6) for s in range(7)]
    assert values == pytest.approx([0, 50, 100, 130, 160, 178, 196], abs=1e-9)
    # tổng phiếu 5 (bàn 4 người) thì V = 50 và điểm giảm đúng một nửa
    assert value_of(BO1, 6, 50, 0.6) == pytest.approx(98, abs=1e-9)


def small_case(pins=None, bans=None, T=5, budget=700000, infeasible=False):
    """Bài nhỏ dựng tay (2 món, 1 người 600 g, nồi 100.000 đ), không dùng build_problem."""
    inst = Instance(
        dishes=[BO1, RN6],
        appetites_g=[600.0],
        budget=budget,
        pot_price=100000,
        votes=[{"bo1": 2, "rn6": 1}],
        pins=pins or {},
        bans=bans or set(),
    )
    dishes = [
        DishLevels(d, 10, inst.pins.get(d.id, 0), T, [], [], [], 0, 0.0)  # check_feasible không đọc c, g, v
        for d in inst.dishes
    ]
    P = Problem(dishes, 0, 0.0, 0, 0.0, 0.0, budget, infeasible, 0.6)
    return inst, P


def test_check_feasible_ok():
    inst, P = small_case()
    assert check_feasible(inst, P, [2, 1]) is True  # 308.000 đ, 450 g
    assert check_feasible(inst, P, [0, 0]) is True  # chỉ tiền nồi


def test_check_feasible_boundary():
    inst, P = small_case(T=6)
    assert check_feasible(inst, P, [6, 0]) is True  # đúng 600 g bằng sức ăn, 607.000 đ


def test_check_feasible_violations():
    inst, P = small_case()
    assert check_feasible(inst, P, [0, 3]) is False  # 750 g > 600 g, tiền vẫn vừa
    assert check_feasible(inst, P, [5, 0]) is True
    _, over_money = small_case(budget=300000)
    assert check_feasible(inst, over_money, [2, 1]) is False  # 308.000 đ > 300.000 đ, gam vẫn vừa
    assert check_feasible(inst, P, [6, 0]) is False  # t = 6 > T = 5
    assert check_feasible(inst, P, [-1, 0]) is False
    assert check_feasible(inst, P, [2]) is False  # thiếu một phần tử
    assert check_feasible(inst, P, [2, 1, 0]) is False  # thừa một phần tử
    assert check_feasible(inst, P, [1.0, 0]) is False  # chỉ nhận int thuần
    _, bad = small_case(infeasible=True)
    assert check_feasible(inst, bad, [0, 0]) is False


def test_check_feasible_pins_and_bans():
    inst, P = small_case(pins={"bo1": 2})
    assert check_feasible(inst, P, [1, 0]) is True  # s = 2 + 1 = 3: 262.000 + 100.000 đ
    assert check_feasible(inst, P, [0, 0]) is True  # chỉ phần ghim
    inst.pins = {"bo1": 3}  # Problem dựng theo ghim 2 nên không còn khớp
    assert check_feasible(inst, P, [0, 0]) is False
    inst2, P2 = small_case()
    inst2.bans = {"rn6"}
    assert check_feasible(inst2, P2, [1, 0]) is False  # món bị bỏ vẫn nằm trong Problem


def by_id(P):
    return {x.dish.id: x for x in P.dishes}


def test_build_problem_ban_10(menu):
    inst = table(menu, "ban_10_nguoi")
    P = build_problem(inst)
    fx = FIXTURE["ban_10_nguoi"]
    assert len(P.dishes) == 34
    assert sum(x.T + 1 for x in P.dishes) == fx["total_levels"] == 1415
    assert P.cap_money == P.cap_money0 == fx["cap_money"] == 2644000
    assert P.cap_gram == P.cap_gram0 == fx["cap_grams"] == 4650
    assert P.forced_value == 0
    assert P.infeasible is False
    assert P.budget == 3000000
    assert P.r == 0.6
    assert [x.dish.id for x in P.dishes] == [d.id for d in menu]
    bo1 = by_id(P)["bo1"]
    assert bo1.V == 100
    assert (bo1.m, bo1.T) == (0, 31)
    assert (bo1.step_c, bo1.step_g) == (76000, 100)
    assert bo1.c[:4] == [0, 93000, 169000, 262000]
    assert bo1.g[:4] == [0, 100, 200, 300]
    assert bo1.v[:4] == pytest.approx([0, 50, 100, 130], abs=1e-9)
    assert {x.dish.id: x.m + x.T for x in P.dishes} == FIXTURE["ban_10_nguoi"]["S_max"]


def test_build_problem_ban_4(menu):
    P = build_problem(table(menu, "ban_4_nguoi"))
    fx = FIXTURE["ban_4_nguoi"]
    assert len(P.dishes) == 30
    assert sum(x.T + 1 for x in P.dishes) == fx["total_levels"] == 491
    assert (P.cap_money, P.cap_gram) == (1012000, 1800)
    assert {d.id for d in menu} - {x.dish.id for x in P.dishes} == {"rn3", "rn7", "tb3", "ml2"}  # V = 0
    bo1, tb2 = by_id(P)["bo1"], by_id(P)["tb2"]
    assert bo1.T == 11
    assert bo1.v[:4] == pytest.approx([0, 25, 50, 65], abs=1e-9)  # tổng phiếu 5, V = 50
    assert tb2.T == 18
    assert (tb2.step_c, tb2.step_g) == (25000, 100)
    assert tb2.c[:4] == [0, 25000, 50000, 75000]
    assert tb2.v[:4] == pytest.approx([0, 20, 32, 39.2], abs=1e-9)
    assert {x.dish.id: x.m + x.T for x in P.dishes} == fx["S_max"]


def test_build_problem_money_is_int(menu):
    P = build_problem(table(menu, "ban_4_nguoi"))
    assert type(P.cap_money) is int and type(P.cap_money0) is int
    assert all(type(x.step_c) is int and all(type(c) is int for c in x.c) for x in P.dishes)
    assert all(x.c[0] == 0 and x.g[0] == 0 and x.v[0] == 0 for x in P.dishes)


def test_build_problem_v_override(menu):
    inst = table(menu, "ban_4_nguoi")
    inst.V_override = {"bo1": 40, "tb2": 10}  # V cuối cùng, đã gồm ×10 (docs/12 chốt 2)
    P = build_problem(inst)
    assert [x.dish.id for x in P.dishes] == ["bo1", "tb2"]
    assert by_id(P)["bo1"].v[:3] == pytest.approx([0, 20, 40], abs=1e-9)
