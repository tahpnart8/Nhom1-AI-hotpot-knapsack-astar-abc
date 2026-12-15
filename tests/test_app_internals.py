"""Test hàm thuần của khối 7 "Bên trong thuật toán" (module B, issue #31, docs/12 chốt 43)."""

import dataclasses
import json
import math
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


# ---- Đường hội tụ ----


def test_curve_data_auto_ban_4(ban4):
    _, _, res = ban4
    hist, U = I._curve_data(res)
    assert len(hist) == 151  # MCN + 1
    assert U == pytest.approx(295, abs=1e-6)  # auto đã chứng minh: U = OPT


def test_curve_data_khong_co_abc():
    assert I._curve_data(None) is None
    assert I._curve_data({"abc": None, "U": 295.0}) is None
    assert I._curve_data({"abc": {"history": [0.0]}, "U": 0.0}) is None


def test_curve_data_bo_U_khong_huu_han():
    hist, U = I._curve_data({"abc": {"history": [1.0, 2.0]}, "U": math.inf})
    assert hist == [1.0, 2.0] and U is None


def test_convergence_figure_co_net_dut_U():
    fig = I._convergence_figure([200.0, 280.0, 290.0, 292.0], 295.0)
    ax = fig.axes[0]
    dashed = [ln for ln in ax.get_lines() if ln.get_linestyle() == "--"]
    assert len(dashed) == 1 and dashed[0].get_ydata()[0] == pytest.approx(295)
    lo, hi = ax.get_ylim()
    assert lo == pytest.approx(200 * 0.97) and hi == pytest.approx(295 * 1.01)
    assert [t.get_text() for t in ax.texts] == ["cận trên U"]
    assert list(ax.get_xticks()) == [0, 2, 3]


def test_convergence_figure_khong_U():
    ax = I._convergence_figure([0.0, 0.0], None).axes[0]
    assert not [ln for ln in ax.get_lines() if ln.get_linestyle() == "--"]


# ---- So sánh 3 chế độ ----


def _r(status, value=0.0, forced=0.0, ratio=None, astar=None):
    return {"status": status, "value": value, "forced_value": forced, "ratio": ratio,
            "time_s": 0.0125, "astar": astar}


def test_conclusion_bon_truong_hop():
    assert I._conclusion(_r("proved")) == "tối ưu (đã chứng minh)"
    assert I._conclusion(_r("astar_limit")) == "chạm giới hạn, chưa có đơn"
    assert I._conclusion(_r("bound_root", ratio=0.957)) == "≥ 95,7% tối ưu"
    assert I._conclusion(_r("bound", ratio=1.0)) == "≥ 100,0% tối ưu"
    assert I._conclusion(_r("infeasible")) == "không hợp lệ"


def test_compare_row_cong_ghim_va_gach_khi_chua_co_don():
    row = I._compare_row("Nhanh (ABC)", _r("bound_root", value=245.0, forced=50.0, ratio=0.97))
    assert row == {"Chế độ": "Nhanh (ABC)", "Điểm": "295", "Thời gian": "13 ms", "Nút A*": "–",
                   "Kết luận": "≥ 97,0% tối ưu"}
    limit = I._compare_row("Chính xác (A*)", _r("astar_limit", astar={"nodes_expanded": 1234}))
    assert limit["Điểm"] == "–" and limit["Nút A*"] == "1.234"


def test_compare_rows_ban_4(ban4):
    _, P, _ = ban4
    rows = I._compare_rows(P)
    assert [r["Chế độ"] for r in rows] == ["Chính xác (A*)", "Nhanh (ABC)", "Tự động (ABC → A*)"]
    astar_row, abc_row, auto_row = rows
    assert astar_row["Điểm"] == auto_row["Điểm"] == "295"
    assert astar_row["Kết luận"] == auto_row["Kết luận"] == "tối ưu (đã chứng minh)"
    assert abc_row["Nút A*"] == "–"
    # ABC so với cận gốc 305 nên không chứng minh được: tối đa 295 / 305 = 96,7%
    assert abc_row["Kết luận"].startswith("≥ ") and abc_row["Kết luận"].endswith("% tối ưu")
    pct = float(abc_row["Kết luận"][2:-8].replace(",", "."))
    assert pct <= 96.7


def test_compare_key_doi_khi_r_doi(ban4):
    inst, _, _ = ban4
    k1 = I._compare_key(inst)
    other = dataclasses.replace(inst, r=0.8)
    assert I._compare_key(other) != k1
    assert I._compare_key(dataclasses.replace(inst)) == k1
