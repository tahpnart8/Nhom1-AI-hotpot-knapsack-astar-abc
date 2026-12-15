"""Test lý do món chưa gọi (docs/04 mục 5, spec issue #22, docs/12 chốt 62)."""

import copy
import dataclasses
import json
from pathlib import Path

import pytest

from hotpot.data import Dish, Instance, load_menu, load_preset
from hotpot.model import DishLevels, Problem, build_problem
from hotpot.whatif import _dish_V, _so_vn, budget_curve, explain_unordered

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["id", "name", "V", "reason", "over_money", "over_gram", "banned"]
EXPECTED = json.loads((ROOT / "tests" / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))
GIAM = "làm giảm tổng điểm vì phải bớt món khác đáng giá hơn"


# ---- Chạy được ngay, không cần data.py và model.py ----

@pytest.mark.parametrize(
    ("v", "text"),
    [(42000, "42.000"), (7000, "7.000"), (100.0, "100"), (0, "0"), (2.5, "3"), (0.5, "1"), (1091.4, "1.091"),
     (2988000, "2.988.000")],
)
def test_so_vn_lam_tron_nua_len_va_nhom_nghin(v, text):
    # Math.round của JS làm tròn nửa lên: 2,5 -> 3, 0,5 -> 1 (round() của Python cho 2 và 0)
    assert _so_vn(v) == text


def test_dish_V_mon_bi_bo():
    d = Dish("x", "Món x", "Thử", 100000, 100.0, True, 55000)
    inst = Instance(dishes=[d], appetites_g=[450], budget=500000, pot_price=0, votes=[{"x": 2}, {"x": 1}, {}])
    assert _dish_V(inst, d) == 30
    assert _dish_V(dataclasses.replace(inst, V_override={"x": 70}), d) == 70


def _tiny(infeasible: bool) -> tuple[Instance, Problem]:
    d = Dish("x", "Món x", "Thử", 100000, 100.0, True, 55000)
    x = DishLevels(dish=d, V=10, m=0, T=1, c=[0, 55000], g=[0, 50.0], v=[0, 5.0], step_c=55000, step_g=50.0)
    inst = Instance(dishes=[d], appetites_g=[450], budget=100000, pot_price=0, votes=[{"x": 1}])
    cap = -1000 if infeasible else 100000
    P = Problem(dishes=[x], cap_money=cap, cap_gram=450.0, cap_money0=cap, cap_gram0=450.0, forced_value=0.0,
                budget=100000, infeasible=infeasible, r=0.6)
    return inst, P


def test_explain_vo_nghiem_tra_rong_bai_tu_dung():
    inst, P = _tiny(infeasible=True)
    assert explain_unordered(inst, P, [0]) == []


def test_explain_sai_do_dai_bai_tu_dung():
    inst, P = _tiny(infeasible=False)
    with pytest.raises(ValueError):
        explain_unordered(inst, P, [0, 0])


# ---- Test bắt buộc trên bàn mẫu (spec issue #22) ----
# Bỏ qua cho tới khi hotpot/data.py và hotpot/model.py (P1-A1, P1-A2) có trên main.

def _demo(name: str, **changes) -> tuple[Instance, Problem]:
    try:
        dishes = load_menu(str(ROOT / "data" / "menu_demo.csv"))
        inst = load_preset(str(ROOT / "data" / "presets_demo.json"), name, dishes)
        if changes:
            inst = dataclasses.replace(inst, **changes)
        P = build_problem(inst)
    except NotImplementedError:
        pytest.skip("chờ hotpot/data.py và hotpot/model.py (P1-A1, P1-A2)")
    return inst, P


def _explain(inst: Instance, P: Problem, levels: list[int]) -> list[dict]:
    try:
        return explain_unordered(inst, P, levels)
    except NotImplementedError:
        pytest.skip("chờ cost_of, gram_of trong hotpot/model.py (P1-A2)")


def _optimal_levels(name: str, P: Problem) -> list[int]:
    """Nghiệm tối ưu của fixture đổi sang levels: bàn mẫu không ghim nên t = s, món ngoài items là 0."""
    s_of = {it["id"]: it["s"] for it in EXPECTED[name]["items"]}
    return [s_of.get(x.dish.id, 0) for x in P.dishes]


def _row(rows: list[dict], dish_id: str) -> dict:
    return next(r for r in rows if r["id"] == dish_id)


def test_explain_ban_4_levels_toi_uu():
    inst, P = _demo("ban_4_nguoi")
    before = (copy.deepcopy(inst), copy.deepcopy(P))
    levels = _optimal_levels("ban_4_nguoi", P)
    rows = _explain(inst, P, levels)
    assert [r["id"] for r in rows] == [
        "bo3", "bo4", "he2", "he3", "hs1", "hs3", "hs4", "hs5", "hs6", "vd2",
        "vd4", "vd5", "rn1", "rn2", "rn5", "rn6", "rn8", "tb4", "ml3", "ml4",
    ]
    assert all(list(r) == KEYS and r["banned"] is False for r in rows)
    bo3 = _row(rows, "bo3")
    assert (bo3["V"], bo3["over_money"], bo3["over_gram"]) == (10, 42000, 100)
    assert bo3["reason"] == "Thêm nửa phần sẽ vượt tiền 42.000 đ, quá sức ăn 100 g"
    hs1 = _row(rows, "hs1")
    assert (hs1["V"], hs1["over_money"], hs1["over_gram"]) == (20, 97000, 100)
    assert _row(rows, "rn6")["reason"] == "Thêm 1 phần sẽ vượt tiền 32.000 đ, quá sức ăn 250 g"
    assert (inst, P) == before  # không sửa inst, P
    assert levels == _optimal_levels("ban_4_nguoi", P)


def test_explain_ban_10_levels_toi_uu():
    inst, P = _demo("ban_10_nguoi")
    rows = _explain(inst, P, _optimal_levels("ban_10_nguoi", P))
    assert len(rows) == 17
    he3 = _row(rows, "he3")
    assert (he3["V"], he3["over_money"], he3["over_gram"]) == (30, 59000, 125)
    assert _row(rows, "rn7")["reason"] == "Thêm nửa phần sẽ vượt tiền 7.000 đ, quá sức ăn 150 g"
    assert _row(rows, "ml2")["reason"] == "Thêm nửa phần sẽ vượt tiền 37.000 đ, quá sức ăn 60 g"


def test_explain_chi_qua_suc_an():
    inst, P = _demo("ban_10_nguoi", budget=3_600_000)
    rows = _explain(inst, P, _optimal_levels("ban_10_nguoi", P))  # đơn tối ưu của ngân sách 3.000.000
    assert len(rows) == 17
    assert all(r["over_money"] == 0 for r in rows)
    bo4 = _row(rows, "bo4")
    assert bo4["reason"] == "Thêm nửa phần sẽ quá sức ăn 90 g"
    assert bo4["over_gram"] == pytest.approx(90)


def test_explain_levels_toan_0():
    inst, P = _demo("ban_4_nguoi")
    rows = _explain(inst, P, [0] * 30)
    assert len(rows) == 30
    assert all(r["over_money"] == 0 and r["over_gram"] == 0 for r in rows)
    bo1 = _row(rows, "bo1")
    assert bo1["V"] == 50
    assert bo1["reason"] == f"Thêm nửa phần sẽ {GIAM}"
    for dish_id in ("tb1", "tb2", "rn6"):  # món không có nửa phần
        assert _row(rows, dish_id)["reason"] == f"Thêm 1 phần sẽ {GIAM}"


def test_explain_ghim_va_bo_mon():
    inst, P = _demo("ban_4_nguoi", pins={"bo1": 2}, bans={"vd1"})
    rows = _explain(inst, P, [0] * len(P.dishes))
    ids = [r["id"] for r in rows]
    assert "bo1" not in ids  # đã ghim nên đã có trong đơn
    # chốt 62: món bị bỏ vẫn hiện, đúng chỗ của nó trong menu, kèm banned = True
    assert len(rows) == 29
    vd1 = _row(rows, "vd1")
    assert vd1 == {"id": "vd1", "name": vd1["name"], "V": 30, "reason": "Bạn đã bỏ món này", "over_money": 0,
                   "over_gram": 0.0, "banned": True}
    assert sum(r["banned"] for r in rows) == 1


def test_explain_vo_nghiem_va_sai_do_dai():
    inst, P = _demo("ban_4_nguoi", budget=100_000)
    assert _explain(inst, P, [0] * len(P.dishes)) == []
    inst, P = _demo("ban_4_nguoi")
    with pytest.raises(ValueError):
        explain_unordered(inst, P, [0] * 29)


# ---- budget_curve (cần solve của P5-B1) ----

def _curve(inst: Instance, **kw) -> list[dict]:
    try:
        return budget_curve(inst, **kw)
    except NotImplementedError:
        pytest.skip("chờ solve trong hotpot/solver.py (P5-B1)")


def _kiem_theo_opt(curve: list[dict], opt: list[float], min_ratio: float | None = None) -> None:
    assert len(curve) == len(opt)
    for c, o in zip(curve, opt, strict=True):
        assert isinstance(c["budget"], int)
        assert list(c) == ["budget", "value", "status"]
        assert c["value"] <= o + 1e-6, c
        if c["status"] == "proved":
            assert c["value"] == pytest.approx(o), c
        if min_ratio is not None:
            assert c["value"] >= min_ratio * o, c


OPT_BAN_4 = [160.8, 200.2, 225.8, 255, 270, 282, 287, 295] + [302] * 9  # [node], 500.000 đến 2.100.000
# [node], 1.200.000 đến 5.400.000
OPT_BAN_10 = [647.6, 788.6, 915.6, 1008.6, 1058.8, 1078.8, 1089] + [1091.4] * 8


def test_budget_curve_ban_4():
    inst, _ = _demo("ban_4_nguoi")
    curve = _curve(inst)
    assert [c["budget"] for c in curve] == list(range(500_000, 2_100_001, 100_000))
    _kiem_theo_opt(curve, OPT_BAN_4)
    assert curve[7]["budget"] == 1_200_000 and curve[7]["value"] == pytest.approx(295)


def test_budget_curve_ban_10():
    inst, _ = _demo("ban_10_nguoi")
    curve = _curve(inst)
    assert [c["budget"] for c in curve] == list(range(1_200_000, 5_400_001, 300_000))
    _kiem_theo_opt(curve, OPT_BAN_10, min_ratio=0.95)
    at_3600 = next(c for c in curve if c["budget"] == 3_600_000)
    assert at_3600["value"] <= 1091.4 + 1e-6


def test_budget_curve_lam_tron_buoc():
    inst, _ = _demo("ban_4_nguoi", budget=2_250_000)
    curve = _curve(inst)
    # bước round(4,5) = 5 -> 250.000 như Math.round của JS; round() của Python cho 200.000
    assert [c["budget"] for c in curve] == list(range(1_000_000, 4_000_001, 250_000))
    _kiem_theo_opt(curve, [282, 297] + [302] * 11)


def test_budget_curve_ngan_sach_nho():
    inst, _ = _demo("ban_4_nguoi", budget=250_000)
    curve = _curve(inst)
    assert [c["budget"] for c in curve] == [238_000, 288_000, 338_000, 388_000, 438_000]
    _kiem_theo_opt(curve, [32, 65, 92, 115, 140])
    inst, _ = _demo("ban_4_nguoi", budget=100_000)
    assert _curve(inst) == []


def test_budget_curve_vo_nghiem_do_ghim():
    inst, _ = _demo("ban_4_nguoi", pins={"bo2": 8})
    curve = _curve(inst)
    assert [c["budget"] for c in curve] == list(range(500_000, 2_100_001, 100_000))
    for c in curve[:6]:  # 500.000 đến 1.000.000: ghim 4 phần bò không vừa tiền
        assert (c["status"], c["value"]) == ("infeasible", 0.0)
    at_1100 = curve[6]
    assert at_1100["budget"] == 1_100_000 and at_1100["status"] != "infeasible"
    assert at_1100["value"] <= 85.28 + 1e-6  # đã cộng 65,28 điểm ghim
    if at_1100["status"] == "proved":
        assert at_1100["value"] == pytest.approx(85.28)


def test_budget_curve_khong_sua_inst_va_mode_sai():
    inst, _ = _demo("ban_4_nguoi")
    before = copy.deepcopy(inst)
    _curve(inst, mode="abc")
    assert inst == before and inst.budget == 1_200_000
    with pytest.raises(ValueError):
        budget_curve(inst, mode="xyz")
