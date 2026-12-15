"""Test hàm thuần của khối 8 và mục "Được thích nhưng chưa gọi" (module C, issue #32, docs/12 chốt 43, 66)."""

import dataclasses
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import app_ui.whatif as W
from hotpot.data import Dish, Instance, load_menu, load_preset
from hotpot.model import build_problem

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((ROOT / "tests" / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))
DUOI = "Đường phẳng dần khi sức ăn bắt đầu chặn trước tiền, và vì điểm mỗi đĩa thêm giảm dần."


def _curve(start: int, step: int, values: list[float]) -> list[dict]:
    return [{"budget": start + i * step, "value": v, "status": "proved"} for i, v in enumerate(values)]


# ---- Câu dưới đường cong ----


def test_curve_message_ban_10():
    values = [647.6, 785, 904.6, 1007.2, 1054.8, 1065.8, 1089] + [1091.4] * 8  # số JS quick, 15 mức
    curve = _curve(1_200_000, 300_000, values)
    assert curve[-1]["budget"] == 5_400_000
    msg = W._curve_message(curve, 3_000_000, 1089)
    assert msg.startswith("Thêm 600.000 đ thì tổng điểm từ 1.089 lên 1.091,4.")  # chốt 67
    assert msg.endswith(DUOI)


def test_curve_message_ban_4():
    values = [160.8, 200.2, 225.8, 255, 270, 282, 287, 295] + [302] * 9  # 17 mức
    curve = _curve(500_000, 100_000, values)
    assert curve[-1]["budget"] == 2_100_000
    assert W._curve_message(curve, 1_200_000, 295).startswith("Thêm 200.000 đ thì tổng điểm từ 295 lên 302.")


def test_curve_message_khong_du_diem():
    assert W._curve_message([], 1_200_000, 295) == ""
    assert W._curve_message(_curve(500_000, 100_000, [160.8]), 1_200_000, 295) == ""
    # mức cuối 1.300.000 < 1.200.000 + 2 bước
    assert W._curve_message(_curve(500_000, 100_000, [160.8] * 9), 1_200_000, 295) == ""


# ---- Dòng "bản giải nhanh" và chấm rỗng (leader chốt trong issue #32) ----


def test_curve_at_noi_suy():
    curve = _curve(1_200_000, 300_000, [600, 900, 1200])
    assert W._curve_at(curve, 1_500_000) == 900  # đúng một điểm
    assert W._curve_at(curve, 1_350_000) == pytest.approx(750)  # giữa hai điểm, như nét vẽ
    assert W._curve_at(curve, 1_200_000) == 600 and W._curve_at(curve, 1_800_000) == 1200
    assert W._curve_at(curve, 1_100_000) is None and W._curve_at(curve, 1_900_000) is None
    assert W._curve_at([], 1_200_000) is None
    assert W._curve_at(curve[:1], 1_200_000) == 600


def test_quick_note_khi_cham_do_cao_hon_duong():
    # bàn 10: solve quick cho mức 3.000.000 là bound 1.068,8, khối 5 giải đầy đủ ra 1.089
    values = [647.6, 781, 904.6, 1007.2, 1053.6, 1070.4, 1068.8] + [1091.4] * 8
    curve = _curve(1_200_000, 300_000, values)
    curve[6]["status"] = "bound"
    assert W._needs_quick_note(curve, 3_000_000, 1089)
    assert not W._needs_quick_note(curve, 3_000_000, 1068.8)  # trùng điểm đường cong thì không cần
    # bàn 4: mức 1.200.000 đã chứng minh 295, chấm đỏ nằm trên đường
    curve4 = _curve(500_000, 100_000, [160.8, 200.2, 225.8, 255, 270, 282, 287, 295] + [302] * 9)
    assert not W._needs_quick_note(curve4, 1_200_000, 295)
    assert not W._needs_quick_note(curve4, 9_000_000, 302)  # ngoài đường cong
    assert W.QUICK_NOTE == (
        "Đường cong dùng bản giải nhanh nên một số mức chỉ là đơn gần tốt nhất; "
        "đơn gọi ở khối 5 được giải đầy đủ."
    )


def _marker_lines(fig):
    ax = fig.axes[0]
    return {line.get_label(): line for line in ax.get_lines() if line.get_marker() == "o"}


def test_figure_cham_rong_cho_muc_chua_chung_minh():
    curve = _curve(1_200_000, 300_000, [647.6, 781, 904.6, 1089, 1091.4])
    curve[1]["status"] = "bound"
    curve[2]["status"] = "bound_root"
    lines = _marker_lines(W._figure(curve, 2_100_000, 1089))
    quick = lines["đơn gần tốt nhất"]
    assert list(quick.get_xdata()) == [1_500_000, 1_800_000]
    assert quick.get_markerfacecolor() == "white"
    assert list(lines["đã chứng minh tối ưu"].get_xdata()) == [1_200_000, 2_100_000, 2_400_000]
    assert W._figure(curve, 2_100_000, 1089).axes[0].get_legend() is not None
    # mọi mức đã chứng minh: không chấm rỗng, không chú giải
    fig = W._figure(_curve(1_200_000, 300_000, [647.6, 1089]), 1_500_000, 1089)
    assert "đơn gần tốt nhất" not in _marker_lines(fig)
    assert fig.axes[0].get_legend() is None


# ---- Khoá đầu vào của đường cong ----


def _inst(**changes) -> Instance:
    a = Dish("a", "Món a", "Thử", 100000, 100.0, True, 55000)
    b = Dish("b", "Món b", "Thử", 30000, 150.0, False, 0)
    inst = Instance(
        dishes=[a, b],
        appetites_g=[450, 600],
        budget=500_000,
        pot_price=100_000,
        votes=[{"a": 2, "b": 0}, {"b": 1}],
    )
    return dataclasses.replace(inst, **changes)


def test_curve_key_doi_khi_dau_vao_doi():
    key = W._curve_key(_inst())
    assert W._curve_key(_inst()) == key
    assert W._curve_key(_inst(votes=[{"a": 2}, {"b": 1}])) == key  # bỏ phiếu 0 không đổi khoá
    for changes in (
        {"budget": 600_000},
        {"votes": [{"a": 1}, {"b": 1}]},
        {"pins": {"a": 1}},
        {"bans": {"b"}},
        {"r": 1.0},
        {"appetites_g": [450, 450]},
        {"pot_price": 120_000},
    ):
        assert W._curve_key(_inst(**changes)) != key, changes


def test_current_score_cong_diem_ghim_va_vo_nghiem():
    class P:  # chỉ cần hai trường
        infeasible = False
        forced_value = 65.28

    assert W._current_score(P, {"value": 20.0}) == pytest.approx(85.28)
    P.infeasible = True
    assert W._current_score(P, {"value": 0.0}) == 0.0


# ---- Dòng "Được thích nhưng chưa gọi" (explain_unordered thay bằng dữ liệu cho sẵn) ----


def test_unordered_rows_nut_theo_nua_phan_va_mon_bi_bo(monkeypatch):
    a = Dish("a", "Món a", "Thử", 100000, 100.0, True, 55000)
    b = Dish("b", "Món b", "Thử", 30000, 150.0, False, 0)
    c = Dish("c", "Món c", "Thử", 50000, 100.0, True, 28000)
    inst = Instance(dishes=[a, b, c], appetites_g=[450], budget=500_000, pot_price=0, votes=[{}], bans={"c"})
    why = [
        {
            "id": "a",
            "name": "Món a",
            "V": 20,
            "reason": "Thêm nửa phần sẽ vượt tiền 5.000 đ",
            "over_money": 5000,
            "over_gram": 0.0,
            "banned": False,
        },
        {
            "id": "b",
            "name": "Món b",
            "V": 10,
            "reason": "Thêm 1 phần sẽ quá sức ăn 50 g",
            "over_money": 0,
            "over_gram": 50.0,
            "banned": False,
        },
        {
            "id": "c",
            "name": "Món c",
            "V": 30,
            "reason": "Bạn đã bỏ món này",
            "over_money": 0,
            "over_gram": 0.0,
            "banned": True,
        },
    ]
    monkeypatch.setattr(W, "explain_unordered", lambda inst, P, levels: why)
    rows = W._unordered_rows(inst, None, [])
    assert [r["id"] for r in rows] == ["a", "b", "c"]
    assert rows[0] == {
        "id": "a",
        "name": "Món a",
        "V": 20,
        "text": "Thêm nửa phần sẽ vượt tiền 5.000 đ",
        "buttons": [("Ghim nửa", 1), ("Ghim 1 phần", 2)],
    }
    assert rows[1]["buttons"] == [("Ghim 1 phần", 1)]  # món không có nửa phần: s = 1 là 1 phần
    assert rows[2]["text"] == "Bạn đã bỏ món này"
    assert rows[2]["buttons"] == [("Gọi lại", None)]
    monkeypatch.setattr(W, "explain_unordered", lambda inst, P, levels: [])
    assert W._unordered_rows(inst, None, []) == []


# ---- Test bắt buộc trên bàn mẫu (spec issue #32) ----
# Bỏ qua cho tới khi hotpot/model.py (P1-A2) và explain_unordered (P5-C1, PR #39) có trên main.


def _demo(name: str, **changes):
    try:
        dishes = load_menu(str(ROOT / "data" / "menu_demo.csv"))
        inst = load_preset(str(ROOT / "data" / "presets_demo.json"), name, dishes)
        if changes:
            inst = dataclasses.replace(inst, **changes)
        P = build_problem(inst)
    except NotImplementedError:
        pytest.skip("chờ hotpot/model.py (P1-A2)")
    return inst, P


def _rows(inst, P, levels):
    try:
        return W._unordered_rows(inst, P, levels)
    except NotImplementedError:
        pytest.skip("chờ explain_unordered (P5-C1) và cost_of, gram_of (P1-A2)")


def _optimal_levels(name: str, P) -> list[int]:
    s_of = {it["id"]: it["s"] for it in EXPECTED[name]["items"]}
    return [s_of.get(x.dish.id, 0) for x in P.dishes]


IDS_BAN_4 = [
    "bo3",
    "bo4",
    "he2",
    "he3",
    "hs1",
    "hs3",
    "hs4",
    "hs5",
    "hs6",
    "vd2",
    "vd4",
    "vd5",
    "rn1",
    "rn2",
    "rn5",
    "rn6",
    "rn8",
    "tb4",
    "ml3",
    "ml4",
]


def test_unordered_rows_ban_4():
    inst, P = _demo("ban_4_nguoi")
    rows = _rows(inst, P, _optimal_levels("ban_4_nguoi", P))
    assert [r["id"] for r in rows] == IDS_BAN_4
    bo3 = next(r for r in rows if r["id"] == "bo3")
    assert bo3["V"] == 10
    assert bo3["text"] == "Thêm nửa phần sẽ vượt tiền 42.000 đ, quá sức ăn 100 g"
    assert bo3["buttons"] == [("Ghim nửa", 1), ("Ghim 1 phần", 2)]
    assert next(r for r in rows if r["id"] == "rn6")["buttons"] == [("Ghim 1 phần", 1)]


def test_unordered_rows_mon_da_bo():
    inst, P = _demo("ban_4_nguoi", bans={"rn1"})
    assert len(P.dishes) == 29
    rows = _rows(inst, P, _optimal_levels("ban_4_nguoi", P))
    assert [r["id"] for r in rows] == IDS_BAN_4  # vẫn 20 dòng, cùng thứ tự menu
    rn1 = next(r for r in rows if r["id"] == "rn1")
    assert (rn1["V"], rn1["text"], rn1["buttons"]) == (30, "Bạn đã bỏ món này", [("Gọi lại", None)])
    bo3 = next(r for r in rows if r["id"] == "bo3")
    assert bo3["text"] == "Thêm nửa phần sẽ vượt tiền 42.000 đ, quá sức ăn 100 g"


def test_unordered_rows_rong():
    inst, _ = _demo("ban_4_nguoi")
    inst, P = _demo("ban_4_nguoi", votes=[{"tb2": 1}] + [{} for _ in inst.votes[1:]])
    assert [x.dish.id for x in P.dishes] == ["tb2"]
    assert _rows(inst, P, [1]) == []


def _render_unordered_page():
    import app_ui.whatif as W

    W.render_unordered()


def test_render_unordered_vo_nghiem_khong_loi():
    # khối 5 ghi res = None khi vô nghiệm (app_ui/order.py); mục này không vẽ gì, không lỗi
    at = AppTest.from_function(_render_unordered_page)
    at.session_state["last_result"] = {"inst": None, "P": None, "res": None, "levels_abs": {}}
    at.run(timeout=30)
    assert not at.exception
    assert not at.button and not at.caption


# ---- Chạy cả app với khối 5 thật (bàn 10 người nạp sẵn) ----


def test_app_ban_10_ve_duong_cong():
    at = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    assert not at.exception
    assert at.session_state["curve_result"] is None  # mở app không tự tính đường cong
    pins = [b.key for b in at.button if b.key.startswith("whatif_pin_")]
    assert pins  # mục "Được thích nhưng chưa gọi" có nút ghim
    at.button(key="whatif_draw").click().run(timeout=120)
    assert not at.exception
    points = at.session_state["curve_result"]["points"]
    assert [c["budget"] for c in points] == list(range(1_200_000, 5_400_001, 300_000))
    captions = [c.value for c in at.caption]
    assert any(c.startswith("Thêm 600.000 đ thì tổng điểm từ 1.089 lên 1.091,4.") for c in captions)
    # dòng giải nhanh hiện đúng khi chấm đỏ 1.089 cao hơn đường cong tại 3.000.000
    # (mức đó bound hay proved tuỳ máy nhanh chậm, nên so theo số thật của lần chạy này)
    assert (W.QUICK_NOTE in captions) == W._needs_quick_note(points, 3_000_000, 1089)
    # ghim một món thì đơn đổi, khoá đổi, đường cong cũ tự ẩn cho tới khi bấm lại
    at.button(key=pins[0]).click().run(timeout=60)
    assert not at.exception
    assert not any("thì tổng điểm từ" in c.value for c in at.caption)  # lý do chưa gọi cũng mở đầu "Thêm"
    assert W.QUICK_NOTE not in [c.value for c in at.caption]
