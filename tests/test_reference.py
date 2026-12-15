"""Test hotpot/reference.py (P2-A1): solver chuẩn PuLP/CBC, làm thước đo OPT (cần pulp < 4)."""

import dataclasses
from pathlib import Path

import pytest

from hotpot.data import Dish, Instance, load_menu, load_preset
from hotpot.model import build_problem, check_feasible, to_order
from hotpot.reference import solve_reference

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
