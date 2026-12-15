"""Test hàm thuần của khối 7 "Bên trong thuật toán" (module B, issue #31, docs/12 chốt 43)."""

import json
from pathlib import Path

import pytest

import app_ui.internals as I
from hotpot.data import load_menu, load_preset
from hotpot.model import build_problem
from hotpot.solver import solve

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((ROOT / "tests" / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))


def _problem(name: str, budget: int | None = None):
    menu = load_menu(str(ROOT / "data" / "menu_demo.csv"))
    inst = load_preset(str(ROOT / "data" / "presets_demo.json"), name, menu)
    return inst, build_problem(inst, budget)


@pytest.fixture(scope="module")
def ban4():
    inst, P = _problem("ban_4_nguoi")
    return inst, P, solve(P, mode="auto")


# ---- Sáu ô số ----


def test_metrics_ban_10_dem_mon_va_muc():
    _, P = _problem("ban_10_nguoi")
    fake = {"time_s": 0.4567, "astar": {"nodes_expanded": 5001, "open_max": 25046},
            "abc": {"evals": 6082}}
    rows = dict(I._metrics(P, fake))
    assert rows["Món được xét (biến nguyên)"] == "34"
    assert rows["Tổng số mức lựa chọn"] == "1.415"  # fixture total_levels
    assert rows["Thời gian"] == "457 ms"
    assert rows["A*: nút mở rộng"] == "5.001"
    assert rows["A*: OPEN lớn nhất"] == "25.046"
    assert rows["ABC: số lần đánh giá"] == "6.082"


def test_metrics_ban_4_auto(ban4):
    _, P, res = ban4
    rows = I._metrics(P, res)
    assert [label for label, _ in rows] == [
        "Món được xét (biến nguyên)", "Tổng số mức lựa chọn", "Thời gian",
        "A*: nút mở rộng", "A*: OPEN lớn nhất", "ABC: số lần đánh giá",
    ]
    d = dict(rows)
    assert d["Món được xét (biến nguyên)"] == str(EXPECTED["ban_4_nguoi"]["n_dishes_in_problem"])
    assert d["Tổng số mức lựa chọn"] == str(EXPECTED["ban_4_nguoi"]["total_levels"])
    assert d["Thời gian"].endswith(" ms")


def test_metrics_che_do_astar_ghi_khong_chay():
    _, P = _problem("ban_4_nguoi")
    rows = dict(I._metrics(P, {"time_s": 0.1, "astar": {"nodes_expanded": 3392, "open_max": 9122},
                               "abc": None}))
    assert rows["ABC: số lần đánh giá"] == "không chạy"
    assert rows["A*: nút mở rộng"] == "3.392"


def test_metrics_che_do_abc_ghi_khong_chay():
    _, P = _problem("ban_4_nguoi")
    rows = dict(I._metrics(P, {"time_s": 0.1, "astar": None, "abc": {"evals": 6000}}))
    assert rows["A*: nút mở rộng"] == "không chạy"
    assert rows["A*: OPEN lớn nhất"] == "–"


def test_metrics_chua_giai_hoac_vo_nghiem():
    assert [v for _, v in I._metrics(None, None)] == ["–"] * 6
    _, P = _problem("ban_4_nguoi", budget=100_000)  # dưới tiền nồi 188.000
    rows = dict(I._metrics(P, None))
    assert rows["Món được xét (biến nguyên)"] == "30"
    assert rows["Thời gian"] == "–"
    assert rows["A*: nút mở rộng"] == "–"
