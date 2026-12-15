"""Test hotpot/reference.py (P2-A1): solver chuẩn PuLP/CBC, làm thước đo OPT (cần pulp < 4)."""

import dataclasses
from pathlib import Path

import pytest

from hotpot.astar import astar
from hotpot.data import Dish, Instance, load_menu, load_preset
from hotpot.model import build_problem, check_feasible, to_order
from hotpot.reference import _status_of, solve_reference

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def menu() -> list[Dish]:
    return load_menu(str(ROOT / "data" / "menu_demo.csv"))


def table(menu: list[Dish], name: str, **changes) -> Instance:
    """Bàn mẫu mới mỗi lần gọi; `changes` đổi r, pins, bans... bằng dataclasses.replace."""
    inst = load_preset(str(ROOT / "data" / "presets_demo.json"), name, menu)
    return dataclasses.replace(inst, **changes) if changes else inst


def solve(inst: Instance, budget: int | None = None):
    P = build_problem(inst, budget)
    return P, solve_reference(P)


def check_solution(inst: Instance, P, res) -> tuple[int, float]:
    """Mọi nghiệm phải qua check_feasible; trả về (tiền gồm nồi, gam) tính từ đơn gọi."""
    assert len(res["levels"]) == len(P.dishes)
    assert all(0 <= t <= x.T for x, t in zip(P.dishes, res["levels"], strict=True))
    assert check_feasible(inst, P, res["levels"]) is True
    order = to_order(P, res["levels"])
    return inst.pot_price + sum(o["cost"] for o in order), sum(o["grams"] for o in order)


def test_reference_ban_4(menu):
    inst = table(menu, "ban_4_nguoi")
    P, res = solve(inst)
    assert res["status"] == "Optimal"
    assert res["value"] == pytest.approx(295, abs=1e-6)
    assert len(res["levels"]) == 30
    cost, grams = check_solution(inst, P, res)
    assert cost == 1193000  # gồm nồi 188.000 đ
    assert grams == pytest.approx(1800, abs=1e-9)
    assert res["time_s"] > 0


def test_reference_ban_10(menu):
    inst = table(menu, "ban_10_nguoi")
    P, res = solve(inst)
    assert res["status"] == "Optimal"
    assert res["value"] == pytest.approx(1089, abs=1e-6)
    assert len(res["levels"]) == 34
    assert sum(x.T + 1 for x in P.dishes) == 1415  # số biến nhị phân của mô hình
    cost, grams = check_solution(inst, P, res)
    assert cost == 2988000
    assert grams == pytest.approx(4650, abs=1e-9)


def test_reference_has_proven_key(menu):
    _, res = solve(table(menu, "ban_4_nguoi"))
    assert set(res) == {"levels", "value", "status", "proven", "time_s"}
    assert res["proven"] is True


def test_reference_empty(menu):
    inst = table(menu, "ban_4_nguoi", votes=[{} for _ in range(4)])  # không ai bình chọn
    P, res = solve(inst)
    assert P.dishes == []
    assert res["levels"] == []
    assert res["value"] == 0.0
    assert res["status"] == "Optimal" and res["proven"] is True


def test_reference_infeasible(menu):
    inst = table(menu, "ban_4_nguoi")
    P, res = solve(inst, budget=150_000)  # thiếu 38.000 đ cho tiền nồi
    assert P.infeasible
    assert res["levels"] == []
    assert res["value"] == 0.0
    assert res["status"] == "Infeasible" and res["status"] != "Optimal"
    assert res["proven"] is False


def test_status_of_codes():
    # sol_status: 1 tối ưu, 2 có nghiệm nhưng chưa chứng minh (chạm giờ), 0 chưa có nghiệm, -1 vô nghiệm
    assert _status_of(1, 1) == ("Optimal", True)
    assert _status_of(2, 1) == ("Solution Found", False)  # LpStatus vẫn báo 1 nhưng không được tin
    assert _status_of(0, 0) == ("No Solution Found", False)
    assert _status_of(-1, -1) == ("Infeasible", False)
    assert _status_of(99, 0) == ("Unknown", False)


def test_reference_budget_3600000(menu):
    inst = table(menu, "ban_10_nguoi")
    P, res = solve(inst, budget=3_600_000)
    assert res["status"] == "Optimal"
    assert res["value"] == pytest.approx(1091.4, abs=1e-6)  # không phải số nguyên
    check_solution(inst, P, res)
    assert P.budget == 3_600_000


def test_reference_r_1(menu):
    inst = table(menu, "ban_4_nguoi", r=1.0)
    P, res = solve(inst)
    assert res["value"] == pytest.approx(405, abs=1e-6)  # fixture ban_4_nguoi_r_bang_1
    check_solution(inst, P, res)


def test_reference_pin(menu):
    inst = table(menu, "ban_10_nguoi", pins={"bo2": 2})
    P, res = solve(inst)
    assert P.forced_value == pytest.approx(30, abs=1e-9)
    assert res["value"] == pytest.approx(1058.8, abs=1e-6)  # value không gồm phần ghim
    assert res["value"] + P.forced_value == pytest.approx(1088.8, abs=1e-6)
    check_solution(inst, P, res)


def test_reference_ban(menu):
    inst = table(menu, "ban_10_nguoi", bans={"bo1"})
    P, res = solve(inst)
    assert len(P.dishes) == 33
    assert res["value"] == pytest.approx(978, abs=1e-6)
    check_solution(inst, P, res)


def test_reference_small_budget(menu):
    inst = table(menu, "ban_4_nguoi")
    P, res = solve(inst, budget=500_000)
    assert res["value"] == pytest.approx(160.8, abs=1e-6)
    check_solution(inst, P, res)


@pytest.mark.parametrize(
    "name, changes",
    [
        ("ban_4_nguoi", {}),
        ("ban_10_nguoi", {}),
        ("ban_10_nguoi", {"pins": {"bo2": 2}}),
        ("ban_10_nguoi", {"bans": {"bo1"}}),
    ],
    ids=["ban_4", "ban_10", "ghim_bo2", "bo_bo1"],
)
def test_reference_matches_astar(menu, name, changes):
    """A* (tự cài đặt) và PuLP (thước đo) phải ra cùng giá trị tối ưu."""
    P = build_problem(table(menu, name, **changes))
    try:
        a = astar(P, time_limit=60, node_limit=3_000_000)
    except NotImplementedError:
        pytest.skip("Chờ P3-B1 (astar) vào main")
    assert a["status"] == "optimal"
    assert a["value"] == pytest.approx(solve_reference(P)["value"], abs=1e-6)
