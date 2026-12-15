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
    to_order,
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


def test_build_problem_budget_arg(menu):
    inst = table(menu, "ban_4_nguoi")
    edge = build_problem(inst, budget=188000)  # đúng bằng tiền nồi
    assert edge.cap_money == 0 and edge.infeasible is False
    low = build_problem(inst, budget=150000)
    assert low.cap_money0 == -38000
    assert low.infeasible is True
    assert low.budget == 150000
    assert len(low.dishes) == 30
    assert sum(x.T + 1 for x in low.dishes) == 30  # mọi T = 0
    assert build_problem(inst).budget == 1200000


def test_pin_half_dish(menu):
    inst = table(menu, "ban_10_nguoi")
    inst.pins = {"bo1": 3}
    P = build_problem(inst)
    bo1 = by_id(P)["bo1"]
    assert P.cap_money == 2382000
    assert P.cap_gram == 4350
    assert P.cap_money0 == 2644000  # trần S vẫn tính trước khi trừ ghim
    assert P.forced_value == pytest.approx(130, abs=1e-9)
    assert (bo1.m, bo1.T) == (3, 28)
    assert bo1.c[:3] == [0, 76000, 169000]
    assert bo1.g[:3] == [0, 100, 200]
    assert bo1.v[:4] == pytest.approx([0, 30, 48, 66], abs=1e-9)
    assert sum(x.T + 1 for x in P.dishes) == 1412


def test_pin_no_half_dish(menu):
    inst = table(menu, "ban_4_nguoi")
    inst.pins = {"tb2": 2}
    P = build_problem(inst)
    tb2 = by_id(P)["tb2"]
    assert (P.cap_money, P.cap_gram) == (962000, 1600)
    assert P.forced_value == pytest.approx(32, abs=1e-9)
    assert (tb2.m, tb2.T) == (2, 16)
    assert tb2.c[:3] == [0, 25000, 50000]
    assert tb2.v[:3] == pytest.approx([0, 7.2, 11.52], abs=1e-9)  # 7,200000000000003 do làm tròn float


def test_pin_on_unliked_dish_ignored(menu):
    inst = table(menu, "ban_4_nguoi")
    inst.pins = {"rn3": 2}  # V = 0 nên ghim bị bỏ qua
    P = build_problem(inst)
    assert P.cap_money == 1012000
    assert len(P.dishes) == 30
    assert P.forced_value == 0


def test_ban(menu):
    inst = table(menu, "ban_4_nguoi")
    inst.bans = {"bo1"}
    P = build_problem(inst)
    assert len(P.dishes) == 29
    assert "bo1" not in by_id(P)
    assert sum(x.T + 1 for x in P.dishes) == 491 - 12


def test_infeasible_two_kinds(menu):
    inst = table(menu, "ban_4_nguoi")
    # (a) ngân sách thấp hơn tiền nồi: app báo "Ngân sách chưa đủ tiền nồi"
    a = build_problem(inst, budget=150000)
    assert a.infeasible and a.cap_money0 < 0
    # (b) ghim quá nhiều Ba chỉ bò: vượt cả tiền lẫn gam, app báo lỗi ghim
    inst.pins = {"bo1": 20}
    b = build_problem(inst)
    assert (b.cap_money, b.cap_gram) == (-678000, -200)
    assert b.infeasible and b.cap_money0 == 1012000
    assert by_id(b)["bo1"].T == 0
    # (c) ghim Mì gói chỉ vượt gam
    inst.pins = {"tb2": 19}
    c = build_problem(inst)
    assert (c.cap_money, c.cap_gram) == (537000, -100)
    assert c.infeasible


def levels_from_items(P, items):
    """Đổi `items` của fixture (mức tuyệt đối s) thành levels tương đối theo thứ tự P.dishes."""
    s_by_id = {it["id"]: it["s"] for it in items}
    return [s_by_id.get(x.dish.id, 0) - x.m for x in P.dishes]


def set_level(P, levels, dish_id, t):
    levels = list(levels)
    levels[[x.dish.id for x in P.dishes].index(dish_id)] = t
    return levels


@pytest.mark.parametrize(
    "name, optimal, cost, grams", [("ban_4_nguoi", 295, 1193000, 1800), ("ban_10_nguoi", 1089, 2988000, 4650)]
)
def test_check_feasible_optimal(menu, name, optimal, cost, grams):
    inst = table(menu, name)
    P = build_problem(inst)
    fx = FIXTURE[name]
    levels = levels_from_items(P, fx["items"])
    assert check_feasible(inst, P, levels) is True
    order = to_order(P, levels)
    assert sum(o["cost"] for o in order) + inst.pot_price == cost == fx["total_cost_incl_pot"]
    assert sum(o["grams"] for o in order) == grams == fx["total_grams"]
    assert sum(o["value"] for o in order) == pytest.approx(optimal, abs=1e-6)  # mốc 295 và 1.089


def test_check_feasible_optimal_ban_4_levels(menu):
    inst = table(menu, "ban_4_nguoi")
    P = build_problem(inst)
    levels = [2, 1, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 4, 0, 1, 0, 0, 0, 0, 2, 0, 0, 0, 1, 2, 0, 2, 0, 0]
    assert levels == levels_from_items(P, FIXTURE["ban_4_nguoi"]["items"])
    assert check_feasible(inst, P, levels) is True


def test_check_feasible_violations_demo(menu):
    inst = table(menu, "ban_4_nguoi")
    P = build_problem(inst)
    zero = [0] * len(P.dishes)
    # vượt tiền: 1.277.000 đ > 1.200.000 đ, gam 910 vẫn vừa
    assert check_feasible(inst, P, set_level(P, set_level(P, zero, "bo2", 9), "bo1", 1)) is False
    # vượt gam: 1.900 g > 1.800 g, tiền 552.000 đ vẫn vừa
    assert check_feasible(inst, P, set_level(P, set_level(P, zero, "vd4", 14), "rn2", 1)) is False
    assert check_feasible(inst, P, set_level(P, zero, "bo1", 12)) is False  # t = 12 > T = 11
    assert check_feasible(inst, P, zero[:-1]) is False  # thiếu một phần tử
    assert check_feasible(inst, build_problem(inst, budget=150000), zero) is False  # bài vô nghiệm
    pinned = table(menu, "ban_10_nguoi")
    pinned.pins = {"bo1": 3}
    P10 = build_problem(pinned)
    assert check_feasible(pinned, P10, [0] * len(P10.dishes)) is True


def test_to_order_ban_4(menu):
    inst = table(menu, "ban_4_nguoi")
    P = build_problem(inst)
    expected = FIXTURE["ban_4_nguoi"]["items"]
    order = to_order(P, levels_from_items(P, expected))
    assert len(order) == len(expected) == 10
    for got, want in zip(order, expected, strict=True):
        assert set(got) == {"id", "name", "s", "qty", "cost", "grams", "value"}
        assert got["id"] == want["id"] and got["name"] == want["name"] and got["s"] == want["s"]
        assert got["qty"] == pytest.approx(want["qty"], abs=1e-9)
        assert got["cost"] == want["cost"] and type(got["cost"]) is int
        assert got["grams"] == pytest.approx(want["grams"], abs=1e-9)
        assert got["value"] == pytest.approx(want["value"], abs=1e-6)


def test_to_order_with_pin_uses_absolute_value(menu):
    inst = table(menu, "ban_10_nguoi")
    inst.pins = {"bo1": 3}
    P = build_problem(inst)
    order = to_order(P, [0] * len(P.dishes))
    assert [o["id"] for o in order] == ["bo1"]  # món chỉ có phần ghim thì vẫn có trong đơn
    assert order[0]["s"] == 3
    assert order[0]["cost"] == 262000
    assert order[0]["value"] == pytest.approx(130, abs=1e-9)  # điểm tuyệt đối, gồm cả phần ghim
