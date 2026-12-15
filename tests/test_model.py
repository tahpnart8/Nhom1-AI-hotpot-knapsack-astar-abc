"""Test hotpot/model.py (P1-A2): tiền, gam, điểm, dựng bài toán, kiểm tra nghiệm."""

import pytest

from hotpot.data import Dish, Instance
from hotpot.model import DishLevels, Problem, check_feasible, cost_of, gram_of, qty, utility, value_of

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
