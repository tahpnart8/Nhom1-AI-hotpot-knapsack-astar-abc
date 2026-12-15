"""Kịch bản demo bàn 10 người chạy trên app thật bằng AppTest (module D, P7-D4, issue #35).

Sáu bước theo docs/07 mục 7 (đã sửa bước 4 theo docs/12 chốt 45), cộng vài ca biên hay gặp khi bảo vệ:
bỏ món, ngân sách thiếu tiền nồi, đổi bàn mẫu giữa chừng. Số mốc lấy từ tests/fixtures/expected_demo.json.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app_ui import encoding, order, state

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")
FIXTURE = json.loads((ROOT / "tests" / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))

BASE_10 = FIXTURE["ban_10_nguoi"]["optimal_value"]  # 1.089
BASE_4 = FIXTURE["ban_4_nguoi"]["optimal_value"]  # 295
BUDGET_3M6 = FIXTURE["ban_10_nguoi_ngan_sach_3600000"]["optimal_value"]  # 1.091,4
R_08 = 1341.4  # docs/07 mục 7 bước 6: bàn 10 người, r = 0,8 (JS ra 1.341,3952)
TIMEOUT = 60


def open_app() -> AppTest:
    at = AppTest.from_file(APP).run(timeout=TIMEOUT)
    assert not at.exception
    return at


def result(at: AppTest) -> dict:
    return at.session_state["last_result"]


def score(at: AppTest) -> float:
    """Tổng điểm đang hiện (gồm điểm ghim), tính từ last_result như khối 5."""
    lr = result(at)
    return order.order_totals(lr["inst"], lr["P"], lr["res"], lr["levels_abs"])["score"]


def levels(at: AppTest) -> dict[str, int]:
    return dict(result(at)["levels_abs"])


def click(at: AppTest, key: str) -> AppTest:
    at.button(key=key).click().run(timeout=TIMEOUT)
    assert not at.exception
    return at


def html(at: AppTest) -> str:
    return "".join(m.value for m in at.markdown)


# ---- Bước 1: nạp bàn 10 người ----


def test_step1_table_10_proved_with_full_bars():
    at = open_app()
    lr = result(at)
    assert lr["res"]["status"] == "proved"
    assert score(at) == pytest.approx(BASE_10)
    totals = order.order_totals(lr["inst"], lr["P"], lr["res"], lr["levels_abs"])
    assert totals["portions"] == pytest.approx(FIXTURE["ban_10_nguoi"]["total_portions"])  # 26,5 phần
    assert totals["cost"] == FIXTURE["ban_10_nguoi"]["total_cost_incl_pot"]  # 2.988.000 đ
    assert totals["per_head"] == pytest.approx(298_800)
    assert totals["grams"] == pytest.approx(FIXTURE["ban_10_nguoi"]["total_grams"])  # đủ sức ăn 4.650 g
    texts = order.totals_texts(totals)
    assert texts["per_head"].startswith("298.800") and texts["portions"].startswith("26,5")
    assert "hdl-sum" in html(at)  # thanh tóm tắt dính


def test_step1_other_tabs_render_without_exception():
    at = open_app()
    assert len(at.tabs) >= 4  # Chốt món, ngân sách, bên trong thuật toán, mô hình
    assert not at.exception
    assert not any("Đang làm" in i.value or "Đang chờ" in i.value for i in at.info)


# ---- Bước 2: "Một món được mã hoá thế nào", Ba chỉ bò Mỹ ----


def test_step2_encoding_table_for_pork_belly_beef():
    at = open_app()
    box = next(sb for sb in at.selectbox if sb.label == encoding.LABEL)
    assert box.value == "bo1"  # mở sẵn Ba chỉ bò Mỹ như demo
    note = next(c.value for c in at.caption if "tối đa s =" in c.value)
    assert "s = 31 (15,5 phần)" in note and "10 × 10 = 100" in note
    text = " ".join(re.sub(r"<[^>]+>", " ", html(at)).split())  # bỏ thẻ để đọc chữ hiện ra
    for cell in ("93.000 đ", "169.000 đ", "262.000 đ", "338.000 đ", "431.000 đ", "507.000 đ"):
        assert cell in text
    assert "196" in text and "+18" in text and "3 phần đang gọi" in text  # s = 6 là mức đang gọi


# ---- Bước 3: bấm "Rất thích" cho món đang chưa gọi ----


def test_step3_more_love_for_unordered_dish_changes_order():
    at = open_app()
    assert levels(at).get("hs1", 0) == 0  # Tôm sú chưa được gọi
    at.button_group(key="vote_hs1").set_value(2).run(timeout=TIMEOUT)  # An: Rất thích
    assert not at.exception
    assert levels(at)["hs1"] >= 1
    assert score(at) == pytest.approx(1108.8)
    assert at.toast[0].value == "Tổng điểm 1.089 → 1.108,8 (+19,8)"


# ---- Bước 4: Ghim 1 phần ở "Được thích nhưng chưa gọi" ----


def test_step4_pin_one_portion_from_unordered_lowers_score_and_pushes_out_dishes():
    at = open_app()
    before = levels(at)
    assert before.get("bo4", 0) == 0
    click(at, "whatif_pin_bo4_2")  # "Ghim 1 phần" = 2 nửa phần
    after = levels(at)
    assert at.session_state["pins"] == {"bo4": 2}
    assert after["bo4"] == 2
    assert score(at) == pytest.approx(1083.8)  # giảm 5,2 điểm
    pushed = [d for d in before if after.get(d, 0) < before[d]]
    assert set(pushed) == {"hs2", "he1"}  # món bị đẩy ra
    assert at.toast[0].value == "Tổng điểm 1.089 → 1.083,8 (−5,2)"
    assert "whatif_pin_bo4_2" not in {b.key for b in at.button}  # món đã vào đơn, rời mục "chưa gọi"


def test_step4_unpin_goes_back_to_optimum():
    at = open_app()
    click(at, "whatif_pin_bo4_2")
    click(at, "order_unpin_bo4")
    assert at.session_state["pins"] == {}
    assert score(at) == pytest.approx(BASE_10)


# ---- Bước 5: đường cong ngân sách ----


def test_step5_budget_curve_flat_after_full_appetite():
    at = open_app()
    assert at.session_state["curve_result"] is None  # chỉ tính khi bấm (docs/07 mục 6)
    click(at, "whatif_draw")
    points = at.session_state["curve_result"]["points"]
    assert len(points) >= 10
    by_budget = {p["budget"]: p for p in points}
    assert by_budget[3_000_000]["value"] == pytest.approx(BASE_10, abs=0.1)
    assert by_budget[3_600_000]["value"] == pytest.approx(BUDGET_3M6, abs=0.1)
    values = [p["value"] for p in points]
    assert values == sorted(values)  # thêm tiền không bao giờ làm điểm tụt
    assert values[-1] - by_budget[3_000_000]["value"] < 5  # thêm 600.000 đ gần như không tăng


# ---- Bước 6: r = 0,8 rồi "So sánh 3 chế độ" ----


def test_step6_decay_08_then_compare_three_modes():
    at = open_app()
    at.selectbox(key="mode_decay").set_value(0.8).run(timeout=TIMEOUT)
    assert not at.exception
    assert result(at)["inst"].r == 0.8
    assert result(at)["res"]["status"] == "proved"
    assert score(at) == pytest.approx(R_08, abs=0.05)
    click(at, "internals_compare")
    rows = at.session_state["compare_result"]["rows"]
    assert [r["Chế độ"] for r in rows] == ["Chính xác (A*)", "Nhanh (ABC)", "Tự động (ABC → A*)"]
    assert rows[0]["Điểm"] == rows[2]["Điểm"] == "1.341,4"  # A* và Tự động cùng tối ưu
    assert rows[0]["Kết luận"] == "tối ưu (đã chứng minh)" and rows[1]["Nút A*"] == "–"
    assert len(at.dataframe) == 1  # bảng đang hiện


def test_changing_decay_hides_stale_compare_table():
    at = open_app()
    click(at, "internals_compare")
    assert at.session_state["compare_result"] is not None
    assert len(at.dataframe) == 1
    at.selectbox(key="mode_decay").set_value(0.5).run(timeout=TIMEOUT)
    assert not at.exception
    assert len(at.dataframe) == 0  # bảng cũ ẩn tới khi bấm lại


# ---- Ca biên khi bảo vệ ----


def test_ban_dish_removes_it_from_order():
    at = open_app()
    assert levels(at).get("bo1", 0) > 0
    click(at, "order_ban_bo1")
    assert "bo1" in at.session_state["bans"]
    assert levels(at).get("bo1", 0) == 0
    assert score(at) < BASE_10


def test_budget_below_pot_price_shows_error_and_dash():
    at = open_app()
    at.number_input(key="pot_budget").set_value(300_000).run(timeout=TIMEOUT)
    assert not at.exception
    assert result(at)["res"] is None and result(at)["levels_abs"] == {}
    assert any("nồi" in e.value for e in at.error)
    assert [m.value for m in at.metric][:3] == ["–", "–", "–"]
    # sửa lại ngân sách thì đơn trở lại, không kẹt trạng thái lỗi
    at.number_input(key="pot_budget").set_value(3_000_000).run(timeout=TIMEOUT)
    assert not at.exception and score(at) == pytest.approx(BASE_10)


def test_preset_switch_clears_pins_bans_and_old_result():
    at = open_app()
    click(at, "whatif_pin_bo4_2")
    click(at, "order_ban_bo1")
    assert at.session_state["pins"] and at.session_state["bans"]
    click(at, "table_preset_4")
    assert at.session_state["pins"] == {} and at.session_state["bans"] == set()
    assert len(at.session_state["members"]) == 4
    assert score(at) == pytest.approx(BASE_4)
    assert result(at)["res"]["status"] == "proved"
    assert at.session_state["compare_result"] is None and at.session_state["curve_result"] is None
    click(at, "table_preset_10")
    assert score(at) == pytest.approx(BASE_10)


def test_no_toast_on_first_open_and_after_preset_switch():
    at = open_app()
    assert len(at.toast) == 0
    click(at, "table_preset_4")
    assert len(at.toast) == 0  # đổi cả bàn thì không so với bàn cũ


def test_real_menu_choice_falls_back_when_file_missing():
    if (ROOT / "data" / "menu.csv").exists():
        pytest.skip("data/menu.csv đã có (#34): ca này không còn áp dụng")
    at = open_app()
    at.radio(key="table_menu").set_value("that").run(timeout=TIMEOUT)
    assert not at.exception
    assert at.session_state["menu_source"] == "demo"
    assert score(at) == pytest.approx(BASE_10)


def test_add_and_delete_member_resolves_and_keeps_votes_consistent():
    at = open_app()
    at.text_input(key="table_new_name").set_value("Khách mới").run(timeout=TIMEOUT)
    click(at, "table_add")
    assert len(at.session_state["members"]) == 11
    assert len(result(at)["inst"].appetites_g) == 11
    assert "Khách mới" in at.session_state["votes"]
    click(at, "table_del_10")
    assert len(at.session_state["members"]) == 10
    assert "Khách mới" not in at.session_state["votes"]
    assert score(at) == pytest.approx(BASE_10)


def test_state_keys_complete_after_first_run():
    at = open_app()
    for k in state.STATE_KEYS:
        assert k in at.session_state
